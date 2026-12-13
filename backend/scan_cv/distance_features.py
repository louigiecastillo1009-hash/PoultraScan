"""Scale-aware feature extraction with four deliberately separate categories.

  pixel       ORIGINAL-photo pixel measurements. They change with camera distance and zoom. Units: px / px^2 / fraction.
  normalised  dimensionless shape descriptors (ratios). Invariant to uniform scaling, but NOT to pose or camera angle.
  calibrated  physical cm / cm^2. Produced ONLY when valid marker calibration exists; otherwise None. Never guessed.
  depth       relative-depth statistics inside the mask. Relative (unit-less), never metres, never camera distance.

No distance correction multiplier exists anywhere in this module. ``PROVENANCE`` records the unit and origin of every
feature so a model can only consume the category it was trained on.
"""
from __future__ import annotations

import cv2
import numpy as np

PIXEL = ("bbox_w_px", "bbox_h_px", "mask_area_px", "occupancy", "major_axis_px", "minor_axis_px", "long_side_frac")
NORMALISED = ("aspect", "axis_ratio", "solidity", "compactness", "bbox_fill", "ellipse_fit_ratio")
CALIBRATED = ("body_length_cm", "body_width_cm", "projected_area_cm2")
DEPTH = ("depth_median", "depth_spread", "depth_std", "depth_separation", "depth_gradient")

PROVENANCE = {
    **{k: {"category": "pixel", "unit": "px" if k.endswith("_px") else "fraction", "scales_with_distance": True} for k in PIXEL},
    "mask_area_px": {"category": "pixel", "unit": "px^2", "scales_with_distance": True},
    **{k: {"category": "normalised", "unit": "ratio", "scales_with_distance": False, "depends_on_pose": True,
           # compactness uses the pixelated perimeter: it drifted with resolution in tests and varied 32 % across three
           # photos of one chicken, so it is recorded but not recommended as a distance-robust input
           "resolution_sensitive": k == "compactness"} for k in NORMALISED},
    **{k: {"category": "calibrated", "unit": "cm" if k.endswith("_cm") else "cm^2", "requires": "valid marker calibration",
           "valid_on": "marker plane only (raised body is approximate)"} for k in CALIBRATED},
    **{k: {"category": "depth", "unit": "relative (not metres)", "metric": False} for k in DEPTH},
}


def _largest_contour(mask: np.ndarray):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return max(cnts, key=cv2.contourArea) if cnts else None


def pixel_and_normalised(mask: np.ndarray) -> tuple[dict, dict] | None:
    """Both categories from one mask (bool, original-photo size). None if the mask is unusable (< 20 px)."""
    h, w = mask.shape[:2]
    cnt = _largest_contour(mask)
    if cnt is None or cv2.contourArea(cnt) < 20 or len(cnt) < 5:
        return None
    area = float(cv2.contourArea(cnt))
    x, y, bw, bh = cv2.boundingRect(cnt)
    (_, _), (rw, rh), _ = cv2.minAreaRect(cnt)
    major, minor = max(rw, rh), max(1e-6, min(rw, rh))
    hull_area = float(cv2.contourArea(cv2.convexHull(cnt)))
    perim = float(cv2.arcLength(cnt, True))
    (_, _), (ea, eb), _ = cv2.fitEllipse(cnt)
    ell_area = np.pi * ea * eb / 4.0
    pixel = {"bbox_w_px": float(bw), "bbox_h_px": float(bh), "mask_area_px": area, "occupancy": area / (w * h),
             "major_axis_px": float(major), "minor_axis_px": float(minor), "long_side_frac": float(major) / max(w, h)}
    norm = {"aspect": float(major / minor), "axis_ratio": float(max(ea, eb) / max(1e-6, min(ea, eb))),
            "solidity": area / max(hull_area, 1e-6), "compactness": float(4 * np.pi * area / max(perim, 1e-6) ** 2),
            "bbox_fill": area / max(bw * bh, 1e-6), "ellipse_fit_ratio": float(area / max(ell_area, 1e-6))}
    return pixel, norm


def calibrated(pixel: dict, calibration: dict | None) -> dict | None:
    """Physical features ONLY from valid marker calibration. Without it: None (no scale is ever assumed)."""
    if not calibration or not calibration.get("available") or not calibration.get("valid", True):
        return None
    pxcm = calibration.get("px_per_cm")
    if not pxcm or pxcm <= 0:
        return None
    return {"body_length_cm": pixel["major_axis_px"] / pxcm, "body_width_cm": pixel["minor_axis_px"] / pxcm,
            "projected_area_cm2": pixel["mask_area_px"] / pxcm ** 2,
            "plane_caveat": calibration.get("plane_caveat") or "scale exact on the marker plane only"}


def depth_block(depth: dict | None) -> dict | None:
    """Relative-depth statistics (already mask-restricted by scan_cv.depth). Labelled non-metric."""
    if not depth or not depth.get("available", True) or depth.get("error"):
        return None
    out = {k: depth[k] for k in DEPTH if depth.get(k) is not None}
    return {**out, "metric": False, "note": "relative depth; not metres, not camera distance"} if out else None


def extract(mask: np.ndarray, calibration: dict | None = None, depth: dict | None = None) -> dict:
    """All four categories for one chicken mask, with provenance. Missing categories are None, never invented."""
    pn = pixel_and_normalised(mask)
    if pn is None:
        return {"status": "NO_USABLE_MASK", "pixel": None, "normalised": None, "calibrated": None, "depth": None}
    pixel, norm = pn
    return {"status": "OK", "pixel": pixel, "normalised": norm, "calibrated": calibrated(pixel, calibration),
            "depth": depth_block(depth), "provenance": PROVENANCE}


def stability(rows: list[dict], names: tuple[str, ...]) -> dict:
    """Coefficient of variation per feature across observations of ONE chicken (lower = more distance-stable)."""
    out = {}
    for n in names:
        v = np.array([r[n] for r in rows if r.get(n) is not None], float)
        out[n] = {"n": int(v.size), "cv_pct": float(v.std(ddof=0) / abs(v.mean()) * 100) if v.size > 1 and v.mean() else None,
                  "min": float(v.min()) if v.size else None, "max": float(v.max()) if v.size else None}
    return out
