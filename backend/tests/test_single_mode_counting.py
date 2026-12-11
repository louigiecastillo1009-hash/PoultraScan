"""Single-chicken scan counting: weak boxes beside a confident chicken must not become "2 chickens"."""
import cv2
import numpy as np

from scan_cv import pipeline
from scan_cv.config import ScanParams

P = ScanParams()


def box(x1, y1, x2, y2, c):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": c}


def jpeg():
    texture = np.random.default_rng(0).integers(90, 190, (800, 1000, 3), dtype=np.uint8)   # sharp, mid-bright
    return cv2.imencode(".jpg", texture, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()


def run(monkeypatch, boxes, mode="single"):
    monkeypatch.setattr(pipeline, "detect", lambda *_: boxes)
    return pipeline.analyze(jpeg(), mode)


def test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(monkeypatch):
    out = run(monkeypatch, [box(300, 200, 700, 600, 0.9), box(740, 300, 800, 380, 0.52)])
    assert out["total_detected"] == 1 and out["ignored_low_confidence"] == 1
    assert out["guidance"]["code"] == "READY" and out["accepted"] is True


def test_two_confident_chickens_still_block_a_single_scan(monkeypatch):
    out = run(monkeypatch, [box(100, 200, 400, 600, 0.9), box(600, 200, 900, 600, 0.85)])
    assert out["total_detected"] == 2 and out["ignored_low_confidence"] == 0
    assert out["guidance"]["code"] == "MULTIPLE_DETECTED" and out["accepted"] is False
    assert out["guidance"]["message"] == "Keep only one chicken in the frame."


def test_only_weak_detections_are_reported_as_low_confidence_not_hidden(monkeypatch):
    out = run(monkeypatch, [box(300, 200, 700, 600, 0.52)])
    assert out["total_detected"] == 1 and out["ignored_low_confidence"] == 0
    assert out["detections"][0]["validation_status"] == "LOW_CONFIDENCE" and out["accepted"] is False


def test_multiple_scan_keeps_every_detection(monkeypatch):
    out = run(monkeypatch, [box(100, 200, 400, 600, 0.9), box(600, 200, 900, 600, 0.52)], mode="multiple")
    assert out["total_detected"] == 2 and out["ignored_low_confidence"] == 0


def test_no_chicken_is_reported_as_no_chicken(monkeypatch):
    out = run(monkeypatch, [])
    assert out["total_detected"] == 0 and out["guidance"]["code"] == "NO_CHICKEN"
