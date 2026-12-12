"""Marker calibration on synthetic ArUco images (functional test; says nothing about real-world accuracy)."""
import cv2
import numpy as np

from scan_cv.calibration import calibrate
from scan_cv.config import ScanParams


def _scene(side_px=100, size=400, marker_id=3, shear=0.0):
    marker = cv2.aruco.generateImageMarker(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50), marker_id, side_px)
    img = np.full((size, size, 3), 255, np.uint8)
    img[100:100 + side_px, 120:120 + side_px] = cv2.cvtColor(marker, cv2.COLOR_GRAY2BGR)
    if shear:
        m = np.float32([[1, shear, 0], [0, 1, 0]])
        img = cv2.warpAffine(img, m, (size, size), borderValue=(255, 255, 255))
    return img


def test_marker_gives_scale_and_structured_fields():
    cal = calibrate(_scene(100), ScanParams(marker_size_cm=5.0))
    assert cal["available"] and cal["valid"] and cal["marker_detected"]
    assert abs(cal["px_per_cm"] - 20.0) < 1.0           # 100 px marker / 5 cm
    assert cal["marker_id"] == 3 and cal["supported_units"] == ["cm"]
    assert cal["camera_intrinsics_available"] is False and cal["reprojection_error"] is None
    assert len(cal["marker_corners_px"]) == 4 and cal["failure_reasons"] == []


def test_scale_follows_configured_marker_size():
    five = calibrate(_scene(100), ScanParams(marker_size_cm=5.0))["px_per_cm"]
    ten = calibrate(_scene(100), ScanParams(marker_size_cm=10.0))["px_per_cm"]
    assert abs(five / ten - 2.0) < 1e-6


def test_missing_marker_is_explicit_and_not_a_scale():
    cal = calibrate(np.full((200, 200, 3), 255, np.uint8), ScanParams())
    assert cal["available"] is False and cal["reason"] == "NO_MARKER" and "px_per_cm" not in cal
    assert cal["failure_reasons"] == ["NO_MARKER"] and cal["marker_detected"] is False


def test_unsupported_marker_id_is_rejected(monkeypatch):
    monkeypatch.setenv("SCAN_MARKER_IDS", "7")
    cal = calibrate(_scene(100, marker_id=3), ScanParams())
    assert cal["available"] is False and cal["reason"] == "MARKER_ID_NOT_SUPPORTED" and cal["marker_detected"]
    monkeypatch.setenv("SCAN_MARKER_IDS", "3")
    assert calibrate(_scene(100, marker_id=3), ScanParams())["available"]
