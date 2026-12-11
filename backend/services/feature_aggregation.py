"""Enhanced Scan: combine what the side photo and the top photo of ONE chicken can each tell us.

Pure functions, no I/O, no provider calls.

Rules that keep this honest:
- Absolute pixel sizes of two different photos are never added or compared: the camera distance and
  zoom differ. Only ratios inside one photo (length-to-width, height-to-length) and fractions of that
  photo are combined across photos.
- Centimetres are only produced when the photo that supplies the value had its own marker scale. A
  scale from one photo is never applied to the other.
- A view with no reliable mask contributes nothing; the other view is still used.
- "Same chicken" is a set of plausibility checks plus the user's own confirmation. A pass means
  "nothing contradicts it", never "proved identical".
- No volume is calculated. Anything derived is labelled experimental.
"""
from __future__ import annotations

import math

# Body length is visible from both the side and the top, so the two should be of the same order.
# Compared as ratios to the photo's own frame this is only a gross sanity check, not a measurement.
MAX_COLOUR_DISTANCE = 0.55        # Hellinger distance between the two colour signatures (0 same .. 1 disjoint)
MAX_LENGTH_RATIO_SPREAD = 2.2     # side length-to-width vs top length-to-width must not differ more than this


def _reliable(view: dict | None) -> bool:
    return bool(view) and view.get("reliable") is True


def colour_distance(a: list[float], b: list[float]) -> float | None:
    """Hellinger distance of two normalised histograms (0..1). None if either is missing."""
    if not a or not b or len(a) != len(b):
        return None
    bc = sum(math.sqrt(x * y) for x, y in zip(a, b))
    return round(math.sqrt(max(0.0, 1.0 - bc)), 3)


def consistency(side: dict | None, top: dict | None, user_confirmed: bool | None) -> dict:
    """Do the two photos plausibly show the same bird? Returns {same_chicken, checks, needs_confirmation}."""
    checks = []
    if not (_reliable(side) and _reliable(top)):
        return {"same_chicken": None, "checks": [{"name": "masks", "ok": None,
                                                  "note": "A reliable outline is missing from one photo."}],
                "needs_confirmation": True, "user_confirmed": user_confirmed}
    distance = colour_distance(side.get("colour_signature") or [], top.get("colour_signature") or [])
    if distance is not None:
        checks.append({"name": "colour", "ok": distance <= MAX_COLOUR_DISTANCE, "distance": distance})
    s_ratio, t_ratio = side.get("length_to_width"), top.get("length_to_width")
    if s_ratio and t_ratio:
        spread = max(s_ratio, t_ratio) / min(s_ratio, t_ratio)
        checks.append({"name": "body_shape", "ok": spread <= MAX_LENGTH_RATIO_SPREAD, "spread": round(spread, 2)})
    failed = [c for c in checks if c["ok"] is False]
    same = None if not checks else (False if failed else True)
    if user_confirmed is False:
        same = False
    return {"same_chicken": same, "checks": checks,
            # Plausibility checks never replace the person's confirmation.
            "needs_confirmation": user_confirmed is not True, "user_confirmed": user_confirmed}


def aggregate(side: dict | None, top: dict | None, *, side_scale_px_per_cm: float | None = None,
              top_scale_px_per_cm: float | None = None) -> dict:
    """Combined, unit-compatible features. Each view is a segmentation.measure() result."""
    out = {"views": {}, "combined": {}, "missing": [], "experimental": {}}
    for name, view in (("side", side), ("top", top)):
        if _reliable(view):
            out["views"][name] = {
                "length_to_width": view["length_to_width"], "mask_area_fraction": view["mask_area_fraction"],
                "solidity": view.get("solidity"), "touches_edge": view.get("touches_edge", []),
            }
        else:
            out["missing"].append(f"{name}_outline")

    combined = out["combined"]
    if _reliable(side):
        combined["side_height_to_length"] = round(side["oriented_width_px"] / side["oriented_length_px"], 3)
        combined["side_area_fraction"] = side["mask_area_fraction"]
        if side_scale_px_per_cm:
            combined["body_length_cm"] = round(side["oriented_length_px"] / side_scale_px_per_cm, 1)
            combined["body_height_cm"] = round(side["oriented_width_px"] / side_scale_px_per_cm, 1)
    if _reliable(top):
        combined["top_width_to_length"] = round(top["oriented_width_px"] / top["oriented_length_px"], 3)
        combined["top_area_fraction"] = top["mask_area_fraction"]
        if top_scale_px_per_cm:
            combined["body_width_cm"] = round(top["oriented_width_px"] / top_scale_px_per_cm, 1)
    if "side_height_to_length" in combined and "top_width_to_length" in combined:
        # Dimensionless: height and width each relative to body length in their own photo.
        combined["height_to_width"] = round(combined["side_height_to_length"] / combined["top_width_to_length"], 3)
    if not (side_scale_px_per_cm or top_scale_px_per_cm):
        out["missing"].append("physical_scale")     # sizes stay in pixels / ratios; no centimetres are claimed
    out["experimental"]["note"] = ("Combined shape ratios are experimental inputs. No body volume is calculated.")
    return out


# ---- health observations from both photos ---------------------------------------------------------
_RANK = {"VISIBLE": 3, "PARTLY_VISIBLE": 2, "NOT_VISIBLE": 1}


def merge_observation(primary: dict, extra: dict) -> dict:
    """Merge a second photo's raw observation (dict) into the primary one for the SAME chicken.

    Regions: the best visibility seen in either photo. Findings: one entry per (region, symptom); an
    OBSERVED finding beats an UNCERTAIN one, so the same sign seen in both photos is reported once.
    Scene, scale reading and the visual weight guess stay the primary photo's. Posture is never a
    finding here: it stays descriptive, so a bird that is simply resting is not turned into illness.
    """
    merged = dict(primary)
    regions = dict(primary.get("regions") or {})
    for region, status in (extra.get("regions") or {}).items():
        if _RANK.get(str(status), 0) > _RANK.get(str(regions.get(region)), 0):
            regions[region] = status
    merged["regions"] = regions

    by_key: dict[tuple, dict] = {}
    for item in list(primary.get("observations") or []) + list(extra.get("observations") or []):
        key = (item.get("region"), item.get("symptom"))
        kept = by_key.get(key)
        if kept is None or (kept.get("status") != "OBSERVED" and item.get("status") == "OBSERVED"):
            by_key[key] = item
    merged["observations"] = list(by_key.values())
    # If either photo was usable the chicken was assessable; unusable only when both were.
    quality = dict(primary.get("image_quality") or {})
    other = extra.get("image_quality") or {}
    quality["usable"] = bool(quality.get("usable", True)) or bool(other.get("usable", True))
    merged["image_quality"] = quality
    merged["chicken_visible"] = bool(primary.get("chicken_visible", True)) or bool(extra.get("chicken_visible", True))
    return merged
