"""Scale calibration from a known-size printed ArUco marker.

A marker gives a trustworthy pixels-per-cm ONLY for the plane the marker lies
in (the scanning surface). A chicken's body is raised above that plane, so
body measurements are approximate and carry a ``plane_caveat``. We never turn
this into a camera-distance claim: distance needs the camera focal length,
which is not known for arbitrary phones.
"""
from __future__ import annotations

import cv2
import numpy as np

from .config import ScanParams

_DICT = cv2.aruco.DICT_4X4_50
_detector = None


def _get_detector():
    global _detector
    if _detector is None:
        _detector = cv2.aruco.ArucoDetector(
            cv2.aruco.getPredefinedDictionary(_DICT), cv2.aruco.DetectorParameters()
        )
    return _detector


def calibrate(image: np.ndarray, params: ScanParams) -> dict:
    """Return calibration info. ``available`` is False if no usable marker."""
    corners, ids, _ = _get_detector().detectMarkers(image)
    if ids is None or len(ids) == 0:
        return {"available": False, "reason": "NO_MARKER", "method": None}

    quad = corners[0].reshape(4, 2).astype(np.float64)
    sides = [np.linalg.norm(quad[i] - quad[(i + 1) % 4]) for i in range(4)]
    mean_side = float(np.mean(sides))
    if mean_side < 8:
        return {"available": False, "reason": "MARKER_TOO_SMALL", "method": None}
    # Perspective skew: how unequal opposite sides are (0 = frontal view).
    skew = float(max(abs(sides[0] - sides[2]), abs(sides[1] - sides[3])) / max(sides))
    if skew > params.max_marker_skew:
        return {"available": False, "reason": "MARKER_SKEWED", "method": None,
                "marker_skew": round(skew, 3)}
    px_per_cm = mean_side / params.marker_size_cm
    h, w = image.shape[:2]
    return {
        "available": True,
        "method": "aruco_marker_plane",
        "px_per_cm": round(px_per_cm, 3),
        "marker_skew": round(skew, 3),
        "marker_id": int(np.ravel(ids)[0]),
        "marker_corners_norm": [[round(x / w, 4), round(y / h, 4)] for x, y in quad.tolist()],
        "plane_caveat": "Scale is exact only on the marker plane; raised body parts are approximate.",
    }
