"""Rule-based, per-detection validation. Pure functions; no I/O.

Each detection gets its own status; one failing bird never invalidates others.
Framing statuses are image-space and are reported as FRAMING, never as cm.
TOO_CLOSE / TOO_FAR are emitted only from a calibrated scale window.
"""
from __future__ import annotations

from utils.user_messages import SCAN_MESSAGES, UPLOAD_MESSAGES

from .config import ScanParams

READY = "READY"
LOW_CONFIDENCE = "LOW_CONFIDENCE"
PARTIALLY_VISIBLE = "PARTIALLY_VISIBLE"
OBSTRUCTED = "OBSTRUCTED"
INSUFFICIENT_FRAMING = "INSUFFICIENT_FRAMING"
TOO_CLOSE = "TOO_CLOSE"
TOO_FAR = "TOO_FAR"
COUNT_ONLY = "COUNT_ONLY"

MESSAGES = SCAN_MESSAGES   # wording lives in utils/user_messages.py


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


def flock_region(detections: list[dict], width: int, height: int, pad: float = 0.10) -> dict | None:
    """Axis-aligned region (ORIGINAL-image pixels) around the accepted chickens, padded and clamped. CONTEXT ONLY: it is not
    used to re-detect (measured: re-detecting on it added nothing), it never replaces the original image, and its share of the
    frame is not evidence of physical distance or of more detail. Computed once, never iterated."""
    boxes = [d["bounding_box"] for d in detections if not d.get("count_only")]
    if not boxes:
        return None
    x1 = min(b["x"] for b in boxes); y1 = min(b["y"] for b in boxes)
    x2 = max(b["x"] + b["width"] for b in boxes); y2 = max(b["y"] + b["height"] for b in boxes)
    px, py = (x2 - x1) * pad, (y2 - y1) * pad
    x1, y1, x2, y2 = max(0.0, x1 - px), max(0.0, y1 - py), min(float(width), x2 + px), min(float(height), y2 + py)
    return {"x": round(x1, 1), "y": round(y1, 1), "width": round(x2 - x1, 1), "height": round(y2 - y1, 1),
            "frame_share": round((x2 - x1) * (y2 - y1) / float(width * height), 3), "chickens": len(boxes),
            "coordinate_space": "original_image_px", "context_only": True}


def display_box(box: dict, others: list[dict], width: int, height: int, pad: float) -> dict:
    """Expand a box for DRAWING only. Proportional padding, clamped to the image, and reduced
    (halved, then removed) when it would push the box further into a neighbouring chicken.
    Measurements, crops and regression keep using the original model box."""
    bw, bh = box["x2"] - box["x1"], box["y2"] - box["y1"]
    base = sum(_inter(box, o) for o in others)
    for factor in (1.0, 0.5, 0.25, 0.0):
        px, py = bw * pad * factor, bh * pad * factor
        grown = {"x1": max(0.0, box["x1"] - px), "y1": max(0.0, box["y1"] - py),
                 "x2": min(float(width), box["x2"] + px), "y2": min(float(height), box["y2"] + py)}
        if sum(_inter(grown, o) for o in others) <= base * 1.05 + 1e-6:
            return grown
    return {k: float(box[k]) for k in ("x1", "y1", "x2", "y2")}


FULL, SUFFICIENT, INSUFFICIENT = "FULL", "SUFFICIENT", "INSUFFICIENT"


def _edges(box, width, height, mx, my) -> list[str]:
    return [name for name, hit in (("left", box["x1"] <= mx), ("top", box["y1"] <= my),
                                   ("right", box["x2"] >= width - mx), ("bottom", box["y2"] >= height - my)) if hit]


def visibility_assessment(visible_share: float, edges: list[str], short_side: float, long_side: float,
                          peer_area: float | None, area: float, params: ScanParams) -> dict:
    """Is there enough of THIS bird in the photo to assess it approximately? Three levels instead of a yes/no edge test.

      FULL          no edge contact: normal assessment, calibrated geometry allowed.
      SUFFICIENT    minor edge contact (one edge): the bird still has a body-sized box of its own, is not a sliver along the
                    border and is not far smaller than its un-clipped neighbours. It proceeds to the approximate visual
                    estimate; calibrated GEOMETRY is withheld because a clipped box under-measures the body.
      INSUFFICIENT  the detector's box itself extends well outside the frame, or the bird sits in a corner, is tiny, is a thin
                    strip, or is much smaller than its neighbours: not enough individual evidence, rescan requested.

    Box-only evidence: a box touching the border says WHERE the bird is, not how much of it is missing, so the missing share is
    never inferred from position. The vision stage still sees the real pixels (its own visibility ratings and chicken_visible
    flag can withhold a result later). Thresholds are engineering choices, not validated body-visibility percentages."""
    ratio = (area / peer_area) if peer_area else None
    base = {"edges": edges, "geometry_eligible": not edges and visible_share >= params.min_body_visibility,
            "peer_area_ratio": None if ratio is None else round(ratio, 2), "evidence": "bounding_box_only", "reason": None}
    if visible_share < params.min_body_visibility:
        return {**base, "level": INSUFFICIENT, "reason": "BOX_EXCEEDS_FRAME"}      # the detector itself extrapolates outside
    if not edges:
        return {**base, "level": FULL}
    if not params.edge_visibility_enabled:
        return {**base, "level": INSUFFICIENT, "reason": "EDGE_CONTACT"}            # previous rule, restorable by one setting
    if len(edges) >= 2:
        return {**base, "level": INSUFFICIENT, "reason": "EDGE_CORNER"}
    if short_side < params.edge_min_side_px:
        return {**base, "level": INSUFFICIENT, "reason": "EDGE_SMALL"}
    if short_side > 0 and long_side / short_side > params.edge_max_aspect:
        return {**base, "level": INSUFFICIENT, "reason": "EDGE_SLIVER"}
    if ratio is not None and ratio < params.edge_min_peer_area_ratio:
        return {**base, "level": INSUFFICIENT, "reason": "EDGE_SMALLER_THAN_PEERS"}
    return {**base, "level": SUFFICIENT, "reason": "EDGE_CONTACT_MINOR"}


def _framing_status(area_frac, params, short_side=None, group=False):
    """Image-space only (never a physical distance). Returns (status, 'small'|'large'|None).
    Single bird: frame share (unchanged). Group photo: the bird's own original-resolution size decides, because every bird in a
    group holds a small share of the frame without lacking detail."""
    if group:
        if short_side is not None and short_side < params.group_min_side_px:
            return INSUFFICIENT_FRAMING, "small"
    elif area_frac < params.min_box_area_fraction and not (short_side is not None and short_side >= params.min_framing_side_px):
        return INSUFFICIENT_FRAMING, "small"
    if area_frac > min(params.max_box_area_fraction, params.too_close_area_fraction):
        return INSUFFICIENT_FRAMING, "large"
    return READY, None


def validate_detections(boxes: list[dict], width: int, height: int,
                        calibration: dict, params: ScanParams, group: bool = False) -> list[dict]:
    frame_area = float(width * height)
    margin_x = params.edge_margin_fraction * width
    margin_y = params.edge_margin_fraction * height
    px_per_cm = calibration.get("px_per_cm") if calibration.get("available") else None
    out = []
    # Median area of the neighbours that do NOT touch an edge: the in-scene reference an edge-touching bird is compared with.
    unclipped = [_clip(b, width, height) for b in boxes if not _edges(b, width, height, margin_x, margin_y)]
    free = sorted(_area(c) for c in unclipped if min(c["x2"] - c["x1"], c["y2"] - c["y1"]) >= params.min_analysis_side_px)
    peer_median = ((free[len(free) // 2] if len(free) % 2 else (free[len(free) // 2 - 1] + free[len(free) // 2]) / 2)
                   if free else None)
    for i, box in enumerate(boxes):
        clipped = _clip(box, width, height)
        full = _area(box)
        visible = _area(clipped) / full if full > 0 else 0.0
        area_frac = _area(clipped) / frame_area if frame_area else 0.0
        edges = _edges(box, width, height, margin_x, margin_y)
        touches_edge = bool(edges)
        covered = 0.0
        if full > 0:
            for j, other in enumerate(boxes):
                if i != j:
                    covered = max(covered, _inter(box, other) / full)

        edges_touched = sum((
            box["x1"] <= margin_x, box["y1"] <= margin_y,
            box["x2"] >= width - margin_x, box["y2"] >= height - margin_y,
        ))
        # The chicken fills the picture: a box this large that also reaches the border is "too close",
        # not "cut off". Only a box that is NOT filling the frame yet reaches a border is a cut-off bird.
        fills_frame = (area_frac > params.too_close_area_fraction
                       or (edges_touched >= 2 and area_frac > params.too_close_edge_area_fraction))

        short_side = min(clipped["x2"] - clipped["x1"], clipped["y2"] - clipped["y1"])
        long_side = max(clipped["x2"] - clipped["x1"], clipped["y2"] - clipped["y1"])
        vis = visibility_assessment(visible, edges, short_side, long_side, peer_median if touches_edge else None,
                                    _area(clipped), params)
        framing = None
        if box["confidence"] < params.low_confidence_below and not box.get("weak_verified") and not box.get("recovery_verified"):
            status = LOW_CONFIDENCE
        elif short_side < params.min_analysis_side_px:
            status = COUNT_ONLY
            framing = "small"
        elif fills_frame:
            status, framing = INSUFFICIENT_FRAMING, "large"
        elif vis["level"] == INSUFFICIENT:
            status, framing = PARTIALLY_VISIBLE, "cut"
        elif covered > params.max_overlap_fraction:
            status = OBSTRUCTED
        elif px_per_cm is not None and params.max_px_per_cm is not None and px_per_cm > params.max_px_per_cm:
            status = TOO_CLOSE
        elif px_per_cm is not None and params.min_px_per_cm is not None and px_per_cm < params.min_px_per_cm:
            status = TOO_FAR
        else:
            status, framing = _framing_status(area_frac, params, short_side, group)

        bw = clipped["x2"] - clipped["x1"]
        bh = clipped["y2"] - clipped["y1"]
        shown = display_box(clipped, [_clip(o, width, height) for j, o in enumerate(boxes) if j != i],
                            width, height, params.display_padding)
        out.append({
            "detection_id": i + 1,
            # None for a chicken recovered WITHOUT a detector box (vision-only): a detector score is never fabricated.
            "confidence": None if box.get("confidence_source") == "none" else round(box["confidence"], 4),
            # True when the detector score was below the threshold and the chicken was recovered by verification instead.
            "weak_verified": bool(box.get("weak_verified")),
            # Internal provenance (never shown to farmers): which mechanism produced this box. Sources are NOT comparable
            # confidence measurements: a score on a targeted crop is not the same quantity as a full-image score.
            "detection_source": box.get("recovery_source") or ("weak_candidate_recovery" if box.get("weak_verified") else "primary_yolo"),
            "recovery": ({"source": box["recovery_source"], "secondary_candidate_id": box.get("secondary_candidate_id"),
                          "proposal_box": box.get("proposal_box"), "confidence_source": box.get("confidence_source"),
                          "refined_by": box.get("refined_by")} if box.get("recovery_source") else None),
            "bounding_box": {"x": round(clipped["x1"], 1), "y": round(clipped["y1"], 1),
                             "width": round(bw, 1), "height": round(bh, 1)},
            "box_norm": {"x": round(clipped["x1"] / width, 4), "y": round(clipped["y1"] / height, 4),
                         "width": round(bw / width, 4), "height": round(bh / height, 4)},
            # Drawing only: padded for visual coverage; confidence and measurements are unchanged.
            "display_box_norm": {"x": round(shown["x1"] / width, 4), "y": round(shown["y1"] / height, 4),
                                 "width": round((shown["x2"] - shown["x1"]) / width, 4),
                                 "height": round((shown["y2"] - shown["y1"]) / height, 4)},
            "count_only": status == COUNT_ONLY,
            # Advisory only: the bird holds a small share of the frame but has enough pixels, so it proceeds. Not a rejection.
            "framing_advisory": ("MOVE_CLOSER" if status == READY and group and area_frac < params.min_box_area_fraction else None),
            "short_side_px": round(short_side, 1),
            # Adaptive visibility: edge contact is evidence, not a verdict. `geometry_eligible` is separate from whether the
            # bird may be assessed visually (status READY with level SUFFICIENT).
            "visibility": vis,
            "visibility_advisory": "EDGE_CONTACT" if status == READY and vis["level"] == SUFFICIENT else None,
            "area_fraction": round(area_frac, 4),
            "body_visibility": round(visible, 3),
            "overlap_fraction": round(covered, 3),
            "validation_status": status,
            "valid": status == READY,
            # "small" = the chicken fills little of the picture, "large" = too much of it (image-space hint).
            "framing": framing,
            "message": (MESSAGES["TOO_FAR"] if status == INSUFFICIENT_FRAMING and framing == "small"
                        else MESSAGES["TOO_CLOSE"] if status == INSUFFICIENT_FRAMING and framing == "large"
                        else MESSAGES["EDGE_CUT"] if status == PARTIALLY_VISIBLE and edges and vis["reason"] != "EDGE_CONTACT"
                        else MESSAGES[status]),
            "upload_message": (UPLOAD_MESSAGES["TOO_FAR"] if status == INSUFFICIENT_FRAMING and framing == "small"
                               else UPLOAD_MESSAGES["TOO_CLOSE"] if status == INSUFFICIENT_FRAMING and framing == "large"
                               else UPLOAD_MESSAGES["EDGE_CUT"] if status == PARTIALLY_VISIBLE and edges and vis["reason"] != "EDGE_CONTACT"
                               else UPLOAD_MESSAGES.get(status, MESSAGES[status])),
        })
    return out
