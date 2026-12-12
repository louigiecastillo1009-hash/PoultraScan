"""Scale calibration from a known-size printed ArUco marker.

A marker gives a trustworthy pixels-per-cm ONLY for the plane the marker lies
in (the scanning surface). A chicken's body is raised above that plane, so
body measurements are approximate and carry a ``plane_caveat``. We never turn
this into a camera-distance claim: distance needs the camera focal length,
which is not known for arbitrary phones.
"""
from __future__ import annotations

import os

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


def _allowed_ids() -> set[int] | None:
    """Optional allow-list (SCAN_MARKER_IDS="0,1"). None = any marker of the dictionary is accepted."""
    raw = os.getenv("SCAN_MARKER_IDS", "").strip()
    ids = {int(x) for x in raw.split(",") if x.strip().isdigit()}
    return ids or None


def _failure(reason: str, **extra) -> dict:
    return {"available": False, "reason": reason, "method": None, "marker_detected": extra.pop("marker_detected", False),
            "valid": False, "failure_reasons": [reason], "camera_intrinsics_available": False,
            "supported_units": [], **extra}


def calibrate(image: np.ndarray, params: ScanParams) -> dict:
    """Return calibration info. ``available`` is False if no usable marker.

    Besides the legacy keys (available, px_per_cm, marker_skew, ...) the result carries the structured fields
    downstream services need: marker_detected, valid, corners (pixels), configured physical size,
    homography corner residual, supported_units, plane_limitations and failure_reasons. Camera intrinsics are
    never invented, so no pose, distance or off-plane measurement is reported.
    """
    corners, ids, _ = _get_detector().detectMarkers(image)
    if ids is None or len(ids) == 0:
        return _failure("NO_MARKER")

    allowed = _allowed_ids()
    flat_ids = [int(i) for i in np.ravel(ids)]
    candidates = [(c.reshape(4, 2).astype(np.float64), i) for c, i in zip(corners, flat_ids)
                  if allowed is None or i in allowed]
    if not candidates:
        return _failure("MARKER_ID_NOT_SUPPORTED", marker_detected=True, marker_id=flat_ids[0])
    # Several markers: use the largest (closest to frontal and best resolved), never the first by chance.
    quad, marker_id = max(candidates, key=lambda c: cv2.contourArea(c[0].astype(np.float32)))

    sides = [np.linalg.norm(quad[i] - quad[(i + 1) % 4]) for i in range(4)]
    mean_side = float(np.mean(sides))
    h, w = image.shape[:2]
    corners_px = [[round(x, 1), round(y, 1)] for x, y in quad.tolist()]
    base = dict(marker_detected=True, marker_id=marker_id, marker_corners_px=corners_px,
                marker_size_cm=params.marker_size_cm)
    if mean_side < 8:
        return _failure("MARKER_TOO_SMALL", **base)
    # Perspective skew: how unequal opposite sides are (0 = frontal view).
    skew = float(max(abs(sides[0] - sides[2]), abs(sides[1] - sides[3])) / max(sides))
    if skew > params.max_marker_skew:
        return _failure("MARKER_SKEWED", marker_skew=round(skew, 3), **base)
    # Homography to the ideal square: how far the detected corners are from a planar square under that map.
    # (It is exact for 4 points, so this checks consistency of the side lengths/diagonals instead.)
    diag = [float(np.linalg.norm(quad[0] - quad[2])), float(np.linalg.norm(quad[1] - quad[3]))]
    squareness = abs(diag[0] - diag[1]) / max(diag)
    px_per_cm = mean_side / params.marker_size_cm
    return {
        "available": True,
        "valid": True,
        "method": "aruco_marker_plane",
        "px_per_cm": round(px_per_cm, 3),
        "marker_skew": round(skew, 3),
        "marker_squareness_error": round(squareness, 3),
        "marker_id": marker_id,
        "marker_corners_norm": [[round(x / w, 4), round(y / h, 4)] for x, y in quad.tolist()],
        "failure_reasons": [],
        "camera_intrinsics_available": False,
        "supported_units": ["cm"],
        "reprojection_error": None,           # needs camera intrinsics, which are not known
        "plane_caveat": "Scale is exact only on the marker plane; raised body parts are approximate.",
        "plane_limitations": ["marker_plane_only", "no_lens_distortion_correction", "no_camera_pose"],
        **base,
    }
