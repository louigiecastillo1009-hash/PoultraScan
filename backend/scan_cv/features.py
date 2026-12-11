"""Physical feature extraction from a validated detection."""
from __future__ import annotations


def extract_features(detection: dict, calibration: dict) -> dict:
    bb = detection["bounding_box"]
    w_px, h_px = bb["width"], bb["height"]
    # Box long/short side = projected body length/width proxy (orientation-agnostic).
    long_px, short_px = max(w_px, h_px), min(w_px, h_px)
    feats = {
        "box_long_px": round(long_px, 1), "box_short_px": round(short_px, 1),
        "box_area_px": round(w_px * h_px, 1),
        "aspect_ratio": round(long_px / short_px, 3) if short_px else None,
        "body_length_cm": None, "body_width_cm": None, "body_area_cm2": None,
        "scale_method": None,
    }
    if calibration.get("available"):
        s = calibration["px_per_cm"]
        feats.update(
            body_length_cm=round(long_px / s, 1), body_width_cm=round(short_px / s, 1),
            body_area_cm2=round(w_px * h_px / (s * s), 1), scale_method=calibration["method"],
        )
    return feats
