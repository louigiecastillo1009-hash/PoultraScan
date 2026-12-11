"""Tiled detection, display padding and count-only classification (coordinate maths and rules)."""
import cv2
import numpy as np

from scan_cv import detector, pipeline
from scan_cv.config import ScanParams
from scan_cv.validation import display_box, validate_detections

P = ScanParams()


def b(x1, y1, x2, y2, c=0.9):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": c}


def test_tile_grid_covers_image_with_overlap_and_respects_cap():
    tiles, size = detector.tile_grid(3000, 2000, 640, 0.25, 40)
    assert size == 640
    assert max(t[0] + t[2] for t in tiles) == 3000 and max(t[1] + t[3] for t in tiles) == 2000
    xs = sorted({t[0] for t in tiles})
    assert all(b_ - a <= 640 * 0.75 + 1 for a, b_ in zip(xs, xs[1:]))
    grown, bigger = detector.tile_grid(3000, 2000, 640, 0.25, 6)
    assert bigger > 640 and (grown is None or len(grown) <= 6)
    assert detector.tile_grid(20000, 20000, 640, 0.25, 12)[0] is None   # refused, never truncated


def test_small_image_is_one_tile():
    assert detector.tile_grid(500, 400, 640, 0.25, 12)[0] == [(0, 0, 500, 400)]


def test_merge_removes_duplicates_but_keeps_close_neighbours():
    dup = [b(100, 100, 200, 200, 0.9), b(104, 102, 203, 201, 0.8)]
    assert len(detector.merge_boxes(dup, P)) == 1
    neighbours = [b(100, 100, 200, 200), b(205, 100, 305, 200)]
    assert len(detector.merge_boxes(neighbours, P)) == 2


def test_tile_boxes_map_to_image_coordinates_and_sliced_birds_are_dropped(monkeypatch):
    class Session:
        def run(self, *_):
            return [None]
    monkeypatch.setattr(detector, "_get_model", lambda: Session())
    monkeypatch.setattr(detector, "preprocess", lambda crop, size: (None, 1.0, 0.0, 0.0))
    calls = []

    def fake_post(out, scale, px, py, tw, th, params):
        calls.append((tw, th))
        return [b(100, 100, 200, 200), b(0, 50, 80, 150)]   # second box is cut by the tile's left border
    monkeypatch.setattr(detector, "postprocess", fake_post)
    image = np.zeros((700, 1300, 3), np.uint8)
    boxes, info = detector.detect_tiled(image, P)
    assert info["tiles"] == len(calls) > 1
    xs = sorted(round(x["x1"]) for x in boxes)
    assert 100 in xs and 100 + 480 in xs            # tile at x=480 -> global x offset
    assert not any(x["x2"] - x["x1"] == 80 and x["x1"] > 0 and round(x["x1"]) % 480 == 0 for x in boxes)


def test_enhance_only_when_large_and_small_or_empty(monkeypatch):
    seen = []
    monkeypatch.setattr(detector, "detect_tiled", lambda im, p: (seen.append(1) or [], {"tiles": 0, "tile_size": 640, "refused": False, "timed_out": False}))
    small = np.zeros((480, 640, 3), np.uint8)
    large = np.zeros((2400, 3200, 3), np.uint8)
    detector.enhance(small, [], P)
    assert not seen                                  # small photo: never tiled in auto mode
    detector.enhance(large, [b(0, 0, 900, 900)], P)
    assert not seen                                  # large birds found: standard is enough
    detector.enhance(large, [], P)
    assert len(seen) == 1                            # nothing found on a big photo: look closer
    detector.enhance(large, [b(0, 0, 100, 100)], P)
    assert len(seen) == 2                            # only tiny birds found
    detector.enhance(large, [], P, enhanced=False)
    assert len(seen) == 2                            # explicit refusal wins
    detector.enhance(small, [], P, enhanced=True)
    assert len(seen) == 2                            # too small to tile even when asked


def test_single_mode_never_tiles(monkeypatch):
    monkeypatch.setattr(pipeline, "detect", lambda *_: [])
    called = []
    monkeypatch.setattr(pipeline, "enhance", lambda im, bx, p, e: (called.append(e) or bx, {"mode": "standard"}))
    tex = np.random.default_rng(1).integers(90, 190, (800, 1000, 3), dtype=np.uint8)
    data = cv2.imencode(".jpg", tex, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()
    pipeline.analyze(data, "single", enhanced=True)
    assert called == [False]


def test_display_box_is_padded_clamped_and_leaves_original_untouched():
    box = b(100, 100, 300, 400)
    shown = display_box(box, [], 1000, 1000, 0.08)
    assert shown["x1"] == 100 - 16 and shown["x2"] == 300 + 16 and shown["y2"] == 400 + 24
    edge = display_box(b(0, 0, 200, 200), [], 210, 210, 0.1)
    assert edge["x1"] == 0 and edge["y1"] == 0 and edge["x2"] == 210 and edge["y2"] == 210
    assert box == b(100, 100, 300, 400)


def test_padding_does_not_push_into_a_neighbour():
    a, c = b(100, 100, 300, 400), b(302, 100, 500, 400)
    shown = display_box(a, [c], 1000, 1000, 0.08)
    assert shown["x2"] <= 302 or shown["x2"] - 300 < 16


def test_validation_exposes_original_and_display_boxes_without_changing_confidence():
    out = validate_detections([b(300, 200, 700, 600, 0.9)], 1000, 800, {"available": False}, P)[0]
    assert out["bounding_box"] == {"x": 300.0, "y": 200.0, "width": 400.0, "height": 400.0}
    assert out["display_box_norm"]["width"] > out["box_norm"]["width"]
    assert out["confidence"] == 0.9


def test_tiny_birds_are_count_only_and_not_health_eligible():
    from services.ai_prediction_service import AIPredictionService
    out = validate_detections([b(10, 10, 40, 40), b(100, 100, 130, 130)], 3000, 2000, {"available": False}, P)
    assert all(d["validation_status"] == "COUNT_ONLY" and d["count_only"] and not d["valid"] for d in out)
    assert "COUNT_ONLY" not in AIPredictionService.HEALTH_ELIGIBLE
    g = pipeline.guidance("multiple", {"issues": []}, out, {"available": False})
    assert g["code"] == "COUNT_ONLY" and g["count"] == 2 and "Counted 2 chickens" in g["message"]
