"""2.5D geometric features from silhouettes (no full 3D reconstruction, no weight).

* Quick Scan (one view): projected length / width / area from the instance mask. Centimetres exist only when a
  validated marker scale exists, and carry the marker-plane caveat. Nothing is inferred about volume.
* Enhanced Scan (side + top from ONE guided session): L from both views must agree, W from the top view and H from
  the side view give a simplified ellipsoid V = pi*L*W*H/6. That is an EXPERIMENTAL shape descriptor, not tissue
  volume and not mass: no density is applied here, and nothing in this module returns a weight.

Unavailable values are None (never 0) and ``provenance`` records where each number came from.
"""
from __future__ import annotations

import math

LENGTH_AGREEMENT_TOL = 0.15    # side/top lengths may differ by this fraction before the pair is called inconsistent
ELLIPSOID_LIMITS = [
    "simplified_ellipsoid_not_measured_volume",
    "feathers_posture_and_skeleton_not_modelled",
    "not_a_mass_and_no_density_applied",
    "marker_plane_scale_only",
]


def _round(value, digits=1):
    return None if value is None else round(float(value), digits)


def view_features(seg: dict | None, calibration: dict | None) -> dict:
    """Projected features for one view. ``seg`` is a scan_cv.segmentation result."""
    out = {"available": False, "reason": None, "length_px": None, "width_px": None, "area_px": None,
           "aspect_ratio": None, "length_cm": None, "width_cm": None, "area_cm2": None,
           "scale_method": None, "provenance": "instance_mask"}
    if not seg or not seg.get("reliable"):
        out["reason"] = (seg or {}).get("reason") or "NO_RELIABLE_MASK"
        return out
    length, width, area = seg["oriented_length_px"], seg["oriented_width_px"], seg["mask_area_px"]
    out.update(available=True, length_px=length, width_px=width, area_px=area,
               aspect_ratio=seg.get("length_to_width"), touches_edge=seg.get("touches_edge") or [])
    if out["touches_edge"]:
        out["reason"] = "MASK_TOUCHES_FRAME_EDGE"       # kept, but the extent may be truncated
    if calibration and calibration.get("available") and calibration.get("px_per_cm"):
        s = calibration["px_per_cm"]
        out.update(length_cm=_round(length / s), width_cm=_round(width / s), area_cm2=_round(area / (s * s)),
                   scale_method=calibration.get("method"))
    return out


def ellipsoid_volume_cm3(length_cm, width_cm, height_cm):
    """V = pi * L * W * H / 6 with L, W, H the FULL diameters. None if any is missing or not positive."""
    dims = (length_cm, width_cm, height_cm)
    if any(d is None or not math.isfinite(d) or d <= 0 for d in dims):
        return None
    return math.pi * length_cm * width_cm * height_cm / 6.0


def fuse_views(side: dict | None, top: dict | None, same_session: bool) -> dict:
    """Combine a side and a top view of the same chicken.

    ``same_session`` must come from the guided scan session; appearance matching is never used to claim identity.
    """
    result = {"views_used": [], "length_cm": None, "width_cm": None, "height_cm": None,
              "ellipsoid_volume_cm3": None, "experimental": True, "limitations": list(ELLIPSOID_LIMITS),
              "status": "INCOMPLETE", "notes": []}
    if side and side.get("available"):
        result["views_used"].append("side")
    if top and top.get("available"):
        result["views_used"].append("top")
    if not same_session:
        result["status"] = "SESSION_NOT_CONFIRMED"
        result["notes"].append("views are not known to show the same chicken")
        return result
    if len(result["views_used"]) < 2:
        result["notes"].append("both a side and a top view are required")
        return result
    if side.get("length_cm") is None or top.get("length_cm") is None:
        result["status"] = "CALIBRATION_REQUIRED"
        result["notes"].append("physical size needs a validated marker in both views")
        return result
    ls, lt = side["length_cm"], top["length_cm"]
    if abs(ls - lt) / max(ls, lt) > LENGTH_AGREEMENT_TOL:
        result["status"] = "VIEWS_INCONSISTENT"
        result["notes"].append(f"length differs between views ({ls} vs {lt} cm)")
        return result
    result.update(length_cm=_round((ls + lt) / 2), width_cm=top["width_cm"], height_cm=side["width_cm"],
                  status="OK")
    vol = ellipsoid_volume_cm3(result["length_cm"], result["width_cm"], result["height_cm"])
    result["ellipsoid_volume_cm3"] = _round(vol)
    return result
