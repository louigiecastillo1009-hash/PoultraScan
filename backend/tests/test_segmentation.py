"""Box-prompted instance masks: geometry, features, exclusion of neighbours, graceful degradation."""
import numpy as np
import cv2
import pytest

from scan_cv import pipeline, segmentation as seg


def _scene():
    """Dark ground, an orange bird-sized ellipse inside the box, and a blue 'scale' block beside it."""
    img = np.full((480, 640, 3), (60, 70, 60), np.uint8)
    cv2.ellipse(img, (260, 250), (110, 70), 0, 0, 360, (40, 120, 220), -1)      # chicken stand-in (BGR)
    cv2.rectangle(img, (420, 180), (560, 340), (200, 80, 30), -1)               # neighbouring object
    truth = np.zeros((480, 640), bool)
    cv2.ellipse(truth.view(np.uint8), (260, 250), (110, 70), 0, 0, 360, 1, -1)
    return img, truth


BOX = {"x1": 140.0, "y1": 160.0, "x2": 385.0, "y2": 340.0, "confidence": 0.9}


@pytest.fixture()
def real(monkeypatch):
    monkeypatch.setenv("SCAN_SEGMENTATION", "true")
    if not seg.available():
        pytest.skip("segmentation model files not present")


def test_mask_follows_the_silhouette_not_the_rectangle_and_leaves_the_neighbour_out(real):
    img, truth = _scene()
    result = seg.segment(img, [BOX])[0]
    assert result["reliable"] is True
    area = result["mask_area_px"]
    assert area == pytest.approx(truth.sum(), rel=0.12)                  # ellipse area, not the box area
    assert area < 0.85 * (BOX["x2"] - BOX["x1"]) * (BOX["y2"] - BOX["y1"])
    cx, cy = result["centroid_norm"]
    assert abs(cx * 640 - 260) < 12 and abs(cy * 480 - 250) < 12          # centred on the bird, not the block
    assert result["oriented_length_px"] == pytest.approx(220, rel=0.1)
    assert result["oriented_width_px"] == pytest.approx(140, rel=0.12)


def test_one_result_per_box_in_the_same_order(real):
    img, _ = _scene()
    second = {"x1": 410.0, "y1": 170.0, "x2": 570.0, "y2": 350.0, "confidence": 0.6}
    results = seg.segment(img, [BOX, second])
    assert len(results) == 2 and results[0]["centroid_norm"][0] < 0.5 < results[1]["centroid_norm"][0]


def test_clean_keeps_only_the_piece_inside_the_chickens_own_box():
    mask = np.zeros((100, 200), bool)
    mask[30:70, 20:80] = True            # the bird
    mask[10:90, 150:190] = True          # something else the model also grabbed, outside the box
    box = {"x1": 15.0, "y1": 25.0, "x2": 90.0, "y2": 75.0, "confidence": 0.9}
    cleaned = seg._clean(mask, box)
    assert cleaned[40, 40] and not cleaned[50, 170]
    assert cleaned.sum() == 40 * 60


@pytest.mark.parametrize("mask_fn,score,reason", [
    (lambda m: m, 0.5, "LOW_MASK_QUALITY"),
    (lambda m: np.zeros_like(m), 0.99, "EMPTY_MASK"),
])
def test_unreliable_masks_say_why_and_carry_no_measurements(mask_fn, score, reason):
    mask = np.zeros((100, 200), bool)
    mask[30:70, 20:80] = True
    box = {"x1": 15.0, "y1": 25.0, "x2": 90.0, "y2": 75.0, "confidence": 0.9}
    out = seg.measure(mask_fn(mask), box, score)
    assert out["reliable"] is False and out["reason"] == reason and "mask_area_px" not in out


def test_a_mask_that_fills_the_whole_box_or_almost_none_of_it_is_rejected():
    box = {"x1": 0.0, "y1": 0.0, "x2": 100.0, "y2": 100.0, "confidence": 0.9}
    full = np.ones((100, 100), bool)
    tiny = np.zeros((100, 100), bool)
    tiny[10:14, 10:30] = True
    assert seg.measure(full, box, 0.95)["reason"] == "IMPLAUSIBLE_MASK"
    assert seg.measure(tiny, box, 0.95)["reason"] == "IMPLAUSIBLE_MASK"


def test_features_are_pixels_and_ratios_only_and_the_contour_is_small():
    mask = np.zeros((200, 300), bool)
    cv2.ellipse(mask.view(np.uint8), (150, 100), (90, 50), 20, 0, 360, 1, -1)
    box = {"x1": 50.0, "y1": 40.0, "x2": 250.0, "y2": 160.0, "confidence": 0.9}
    out = seg.measure(mask, box, 0.95)
    assert out["reliable"] and len(out["contour_norm"]) <= seg.CONTOUR_POINTS
    assert out["length_to_width"] == pytest.approx(1.8, rel=0.1)
    assert not any(k.endswith("_cm") or k.endswith("_cm2") for k in out)


def test_switch_off_gives_no_masks_and_a_missing_model_falls_back_to_the_light_engine(monkeypatch):
    img, _ = _scene()
    monkeypatch.setenv("SCAN_SEGMENTATION", "false")
    assert seg.segment(img, [BOX]) == [None]
    monkeypatch.setenv("SCAN_SEGMENTATION", "true")
    monkeypatch.setenv("SCAN_SEG_ENGINE", "sam")
    monkeypatch.setattr(seg, "_enc", None)
    monkeypatch.setattr(seg, "_load_failed", True)
    result = seg.segment(img, [BOX])[0]
    assert result["engine"] == "grabcut"                  # no model file: still measured, never an error


def test_centimetres_only_appear_with_a_marker_scale(monkeypatch):
    boxes = [dict(BOX)]
    reliable = seg.measure(_scene()[1], BOX, 0.95)
    monkeypatch.setattr(seg, "segment", lambda image, b: [reliable])
    dets = [{"features": {}, "box_source": None}]
    pipeline.attach_segmentation(None, boxes, dets, {"available": False})
    assert "oriented_length_cm" not in dets[0]["features"]["mask"]
    dets = [{"features": {}, "box_source": None}]
    pipeline.attach_segmentation(None, boxes, dets, {"available": True, "px_per_cm": 10.0})
    assert dets[0]["features"]["mask"]["oriented_length_cm"] == pytest.approx(reliable["oriented_length_px"] / 10, abs=0.1)


def test_the_whole_photo_region_is_never_segmented():
    dets = [pipeline.whole_photo_detection(640, 480)]
    pipeline.attach_segmentation(None, [{}], dets, {"available": False})
    assert "segmentation" not in dets[0]


def test_engine_choice_protects_a_small_host(monkeypatch):
    monkeypatch.delenv("SCAN_SEG_ENGINE", raising=False)
    monkeypatch.setattr(seg, "memory_headroom_mb", lambda: 260.0)           # a 512 MB instance
    assert seg.engine() == "grabcut"
    monkeypatch.setattr(seg, "memory_headroom_mb", lambda: 4000.0)
    assert seg.engine() == "sam" or not seg.available_sam()
    monkeypatch.setattr(seg, "memory_headroom_mb", lambda: None)            # unknown: be safe
    assert seg.engine() == "grabcut"
    monkeypatch.setenv("SCAN_SEG_ENGINE", "sam")
    assert seg.engine() == "sam"


def test_grabcut_engine_follows_the_silhouette_and_rejects_a_mask_missing_the_box_centre(monkeypatch):
    monkeypatch.setenv("SCAN_SEGMENTATION", "true")
    monkeypatch.setenv("SCAN_SEG_ENGINE", "grabcut")
    img, truth = _scene()
    out = seg.segment(img, [BOX])[0]
    assert out["engine"] == "grabcut" and out["reliable"] is True
    assert out["mask_area_px"] == pytest.approx(truth.sum(), rel=0.2)
    box_centre_off = {"x1": 400.0, "y1": 20.0, "x2": 620.0, "y2": 140.0, "confidence": 0.9}   # empty background
    bad = seg.segment(img, [box_centre_off])[0]
    assert bad["reliable"] is False


def test_grabcut_is_light_on_memory_and_time():
    import time
    img, _ = _scene()
    started = time.perf_counter()
    seg._grabcut_masks(img, [BOX])
    assert time.perf_counter() - started < 3.0
