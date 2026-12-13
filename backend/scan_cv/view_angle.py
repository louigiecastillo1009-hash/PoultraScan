"""Camera-angle classification and model routing (no AI call, no model, constant time).

Evidence actually measured (backend/docs/DISTANCE_ROBUSTNESS.md): mask solidity separates the overhead Kaggle birds
(134 reliable frames, median 0.91) from handheld smartphone photos (9 reliable photos, median 0.73) with balanced
accuracy 0.94 at 0.78, but with an overlap zone. Geometry CANNOT tell side from front, rear or oblique. So:

  * top_view      geometry says overhead-like (solidity >= TOP_MIN) and no contrary evidence
  * <named view>  side/front/rear/oblique ONLY when explicit evidence names it (e.g. the existing vision observer's
                  posture/regions or landmarks), and it does not contradict the geometry
  * unknown       everything else, including the overlap zone. Certainty is never fabricated.

``compatible_models`` routes a photo only to models whose declared ``supported_camera_angles`` contain its angle, so
a side photo can never reach the overhead (Kaggle) candidate, whose cross-dataset test failed completely.
"""
from __future__ import annotations

ANGLES = ("top_view", "side_view", "front_view", "rear_view", "oblique_view", "unknown")
TOP_MIN = 0.85         # >= p10 of overhead birds; above every handheld bird except one (0.87) in the 9 measured
NON_TOP_MAX = 0.80     # at/below this the silhouette has legs/neck/tail structure typical of handheld photos
_NAMED = {"side": "side_view", "side_view": "side_view", "front": "front_view", "front_view": "front_view",
          "rear": "rear_view", "rear_view": "rear_view", "back": "rear_view", "oblique": "oblique_view",
          "oblique_view": "oblique_view", "top": "top_view", "top_view": "top_view"}


def classify(normalised: dict | None, evidence: dict | None = None) -> dict:
    """``normalised``: the scan_cv.distance_features normalised block. ``evidence``: optional {"named_view": str}
    from an already-available observation (never triggers a new provider request)."""
    if not normalised or normalised.get("solidity") is None:
        return _out("unknown", "no_usable_silhouette", "none")
    s = float(normalised["solidity"])
    geometry = "top_like" if s >= TOP_MIN else "non_top" if s <= NON_TOP_MAX else "ambiguous"
    named = _NAMED.get(str((evidence or {}).get("named_view") or "").lower())
    if named and named != "top_view" and geometry != "top_like":
        return _out(named, "named_by_evidence", "evidence", geometry, s)
    if named == "top_view" and geometry == "non_top":
        return _out("unknown", "evidence_contradicts_geometry", "conflict", geometry, s)
    if named and geometry == "top_like" and named != "top_view":
        return _out("unknown", "evidence_contradicts_geometry", "conflict", geometry, s)
    if geometry == "top_like":
        return _out("top_view", "overhead_silhouette", "geometry", geometry, s)
    if geometry == "non_top":
        return _out("unknown", "handheld_silhouette_view_not_named", "geometry", geometry, s)
    return _out("unknown", "ambiguous_silhouette", "geometry", geometry, s)


def _out(angle, reason, source, geometry=None, solidity=None) -> dict:
    return {"camera_angle": angle, "reason": reason, "source": source, "geometry_class": geometry,
            "solidity": None if solidity is None else round(solidity, 3),
            "validated": ("top vs non-top only (Kaggle 134 / local 9 frames)" if source in ("geometry",)
                          else "named views: not benchmarked (no labelled side/front/rear photos)")}


def compatible_models(angle: str, models: list[dict]) -> list[dict]:
    """Models (artifact dicts) whose ``supported_camera_angles`` include this angle. Unknown matches nothing."""
    if angle not in ANGLES or angle == "unknown":
        return []
    return [m for m in models if angle in (m.get("supported_camera_angles") or [])
            and angle not in (m.get("unsupported_camera_angles") or [])]


def approved_models(directory: str | None = None) -> list[dict]:
    """Approved angle-specific uncalibrated models (``models/approved_uncalibrated/*.json``, approval_status
    == "approved"). None exist today: the only overhead candidate is experimental and failed cross-dataset testing."""
    import glob
    import json
    import os
    directory = directory or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models",
                                          "approved_uncalibrated")
    out = []
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                art = json.load(fh)
        except (OSError, ValueError):
            continue
        if art.get("approval_status") == "approved":
            out.append(art)
    return out
