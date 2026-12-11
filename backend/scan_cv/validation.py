"""Rule-based, per-detection validation. Pure functions; no I/O.

Each detection gets its own status; one failing bird never invalidates others.
Framing statuses are image-space and are reported as FRAMING, never as cm.
TOO_CLOSE / TOO_FAR are emitted only from a calibrated scale window.
"""
from __future__ import annotations

from .config import ScanParams

READY = "READY"
LOW_CONFIDENCE = "LOW_CONFIDENCE"
PARTIALLY_VISIBLE = "PARTIALLY_VISIBLE"
OBSTRUCTED = "OBSTRUCTED"
INSUFFICIENT_FRAMING = "INSUFFICIENT_FRAMING"
TOO_CLOSE = "TOO_CLOSE"
TOO_FAR = "TOO_FAR"

MESSAGES = {
    READY: "Ready for analysis.",
    LOW_CONFIDENCE: "Low detection confidence. Improve lighting or framing, then rescan.",
    PARTIALLY_VISIBLE: "Chicken is partly outside the frame. Position the whole chicken inside the scanning area.",
    OBSTRUCTED: "Chicken is overlapped or obstructed by another. Separate them and rescan.",
    INSUFFICIENT_FRAMING: "Chicken is framed poorly. Adjust how much of the frame it fills.",
    TOO_CLOSE: "Camera is too close for the calibrated scale. Move your camera farther away.",
    TOO_FAR: "Camera is too far for the calibrated scale. Move your camera closer.",
}


def _area(b):
    return max(0.0, b["x2"] - b["x1"]) * max(0.0, b["y2"] - b["y1"])


def _inter(a, b):
    w = min(a["x2"], b["x2"]) - max(a["x1"], b["x1"])
    h = min(a["y2"], b["y2"]) - max(a["y1"], b["y1"])
    return max(0.0, w) * max(0.0, h)


def _clip(box, width, height):
    return {
        "x1": max(0, box["x1"]), "y1": max(0, box["y1"]),
        "x2": min(width, box["x2"]), "y2": min(height, box["y2"]),
    }


def _framing_status(area_frac, params):
    if area_frac < params.min_box_area_fraction:
        return INSUFFICIENT_FRAMING
    if area_frac > params.max_box_area_fraction:
        return INSUFFICIENT_FRAMING
    return READY


def validate_detections(boxes: list[dict], width: int, height: int,
                        calibration: dict, params: ScanParams) -> list[dict]:
    frame_area = float(width * height)
    margin_x = params.edge_margin_fraction * width
    margin_y = params.edge_margin_fraction * height
    px_per_cm = calibration.get("px_per_cm") if calibration.get("available") else None
    out = []
    for i, box in enumerate(boxes):
        clipped = _clip(box, width, height)
        full = _area(box)
        visible = _area(clipped) / full if full > 0 else 0.0
        area_frac = _area(clipped) / frame_area if frame_area else 0.0
        touches_edge = (
            box["x1"] <= margin_x or box["y1"] <= margin_y
            or box["x2"] >= width - margin_x or box["y2"] >= height - margin_y
        )
        covered = 0.0
        if full > 0:
            for j, other in enumerate(boxes):
                if i != j:
                    covered = max(covered, _inter(box, other) / full)

        if box["confidence"] < params.low_confidence_below:
            status = LOW_CONFIDENCE
        elif visible < params.min_body_visibility or touches_edge:
            status = PARTIALLY_VISIBLE
        elif covered > params.max_overlap_fraction:
            status = OBSTRUCTED
        elif px_per_cm is not None and params.max_px_per_cm is not None and px_per_cm > params.max_px_per_cm:
            status = TOO_CLOSE
        elif px_per_cm is not None and params.min_px_per_cm is not None and px_per_cm < params.min_px_per_cm:
            status = TOO_FAR
        else:
            status = _framing_status(area_frac, params)

        bw = clipped["x2"] - clipped["x1"]
        bh = clipped["y2"] - clipped["y1"]
        out.append({
            "detection_id": i + 1,
            "confidence": round(box["confidence"], 4),
            "bounding_box": {"x": round(clipped["x1"], 1), "y": round(clipped["y1"], 1),
                             "width": round(bw, 1), "height": round(bh, 1)},
            "box_norm": {"x": round(clipped["x1"] / width, 4), "y": round(clipped["y1"] / height, 4),
                         "width": round(bw / width, 4), "height": round(bh / height, 4)},
            "area_fraction": round(area_frac, 4),
            "body_visibility": round(visible, 3),
            "overlap_fraction": round(covered, 3),
            "validation_status": status,
            "valid": status == READY,
            "message": MESSAGES[status],
        })
    return out
