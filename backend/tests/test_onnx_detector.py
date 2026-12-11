"""ONNX detector: pre/post-processing, failure handling, and no PyTorch in the app path."""
import os
import subprocess
import sys

import numpy as np
import pytest

from scan_cv import detector
from scan_cv.config import ScanParams
from scan_cv.detector import DetectorUnavailable, letterbox, postprocess, preprocess

BACKEND = os.path.join(os.path.dirname(__file__), "..")
PARAMS = ScanParams()


def test_letterbox_keeps_aspect_ratio_and_centres_with_grey_padding():
    image = np.full((300, 600, 3), 255, np.uint8)          # wide image
    out, scale, pad_x, pad_y = letterbox(image, 640)
    assert out.shape == (640, 640, 3) and scale == pytest.approx(640 / 600)
    assert pad_x == 0 and pad_y == pytest.approx(160, abs=1)
    assert out[0, 0].tolist() == [114, 114, 114] and out[320, 320].tolist() == [255, 255, 255]


def test_preprocess_gives_rgb_chw_float_in_unit_range():
    image = np.zeros((100, 100, 3), np.uint8)
    image[..., 0] = 255                                      # pure BLUE in BGR
    tensor, *_ = preprocess(image, 640)
    assert tensor.shape == (1, 3, 640, 640) and tensor.dtype == np.float32
    assert tensor[0, 2, 320, 320] == 1.0 and tensor[0, 0, 320, 320] == 0.0   # blue is the last RGB channel


def raw(*rows):
    """rows of (cx, cy, w, h, score) in letterboxed pixels -> a (1, 5, N) model output."""
    return np.array(rows, np.float32).T[None]


def test_postprocess_maps_boxes_back_to_original_pixels_and_filters_by_confidence():
    # original 1280x640 image -> scale 0.5, pad_y 160. Box centred at (320,320) 100x100 in letterbox space.
    out = postprocess(raw((320, 320, 100, 100, 0.9), (50, 50, 20, 20, 0.2)), 0.5, 0.0, 160.0, 1280, 640, PARAMS)
    assert len(out) == 1
    b = out[0]
    assert (b["x1"], b["y1"], b["x2"], b["y2"]) == pytest.approx((540, 220, 740, 420), abs=0.01)
    assert b["confidence"] == pytest.approx(0.9)


def test_nms_merges_duplicates_and_keeps_separate_birds_best_first():
    out = postprocess(raw((200, 200, 100, 100, 0.95), (204, 202, 100, 100, 0.8), (500, 500, 100, 100, 0.7)),
                      1.0, 0.0, 0.0, 640, 640, PARAMS)
    assert [round(b["confidence"], 2) for b in out] == [0.95, 0.7]


def test_boxes_are_clipped_to_the_image_and_empty_output_is_empty():
    out = postprocess(raw((10, 10, 100, 100, 0.9)), 1.0, 0.0, 0.0, 640, 640, PARAMS)
    assert (out[0]["x1"], out[0]["y1"]) == (0.0, 0.0)
    assert postprocess(raw((10, 10, 5, 5, 0.01)), 1.0, 0.0, 0.0, 640, 640, PARAMS) == []


def test_max_detections_is_respected():
    rows = [(60 + 40 * i, 100, 30, 30, 0.9 - i * 0.01) for i in range(10)]
    params = ScanParams(max_detections=3)
    assert len(postprocess(raw(*rows), 1.0, 0.0, 0.0, 640, 640, params)) == 3


def test_missing_model_is_a_503_style_error_never_a_silent_pass(monkeypatch):
    monkeypatch.setattr(detector, "_session", None)
    monkeypatch.setattr(detector, "MODEL_PATH", os.path.join(BACKEND, "models", "missing.onnx"))
    with pytest.raises(DetectorUnavailable):
        detector.detect(np.zeros((100, 100, 3), np.uint8), PARAMS)


def test_real_model_runs_on_a_blank_image_without_inventing_chickens():
    assert detector.detect(np.full((480, 640, 3), 127, np.uint8), PARAMS) == []


def test_real_model_finds_chickens_in_a_real_photo():
    import glob
    import cv2
    paths = sorted(glob.glob(os.path.join(BACKEND, "static", "debug_uploads", "*.jpg")))
    if not paths:
        pytest.skip("no sample photos available")
    found = sum(len(detector.detect(cv2.imread(p), PARAMS)) for p in paths[:10])
    assert found > 0
    box = detector.detect(cv2.imread(paths[0]), PARAMS)
    for b in box:
        assert 0 <= b["x1"] < b["x2"] and 0 <= b["y1"] < b["y2"] and 0.0 < b["confidence"] <= 1.0


def test_the_application_path_never_imports_pytorch_or_ultralytics():
    code = ("import sys; sys.path.insert(0, '.');"
            "import scan_cv.pipeline, scan_cv.detector, services.scan_validation_service,"
            "services.health_engine, ai.orchestrator, ai.agents, utils.health_observation;"
            "bad = sorted(m for m in ('torch', 'torchvision', 'ultralytics') if m in sys.modules);"
            "print('IMPORTED:' + ','.join(bad))")
    out = subprocess.run([sys.executable, "-c", code], cwd=BACKEND, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-500:]
    assert out.stdout.strip().endswith("IMPORTED:")


def _box(x1, y1, x2, y2, c=0.9):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": c}


def test_false_positive_filter_drops_tiny_oddly_shaped_and_nested_boxes():
    from scan_cv.detector import filter_false_positives
    boxes = [
        _box(100, 100, 300, 300, 0.9),    # real bird
        _box(150, 150, 250, 250, 0.8),    # nested inside the real bird (e.g. a head)
        _box(10, 10, 20, 20, 0.85),       # tiny speck
        _box(400, 100, 440, 500, 0.8),    # tall thin post (aspect 0.1)
        _box(400, 400, 600, 600, 0.7),    # second real bird
    ]
    kept = filter_false_positives(boxes, 640, 640, PARAMS)
    assert [(b["x1"], b["y1"]) for b in kept] == [(100, 100), (400, 400)]


def test_min_confidence_default_is_strict():
    assert PARAMS.min_confidence >= 0.5


def test_gemini_filter_drops_low_confidence_nested_and_odd_boxes():
    from utils.gemini_image_counter import _filter_implausible

    def d(x, y, w, h, c):
        return {"x": x, "y": y, "width": w, "height": h, "confidence": c}

    dets = [
        d(300, 300, 200, 200, 90),   # real
        d(300, 300, 100, 100, 85),   # nested inside it
        d(700, 300, 200, 200, 40),   # low confidence (e.g. another animal)
        d(500, 500, 10, 10, 95),     # tiny
        d(800, 800, 20, 300, 90),    # thin post
        d(700, 700, 180, 180, 75),   # real, second
    ]
    kept = _filter_implausible(dets, 1000, 1000)
    assert [(k["x"], k["y"]) for k in kept] == [(300, 300), (700, 700)]
