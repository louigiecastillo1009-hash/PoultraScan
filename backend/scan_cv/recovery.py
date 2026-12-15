"""Bounded missed-detection recovery for multiple-chicken photos.

The first detector pass is always the standard one (one 640 px letterboxed inference). Recovery is a SECOND stage
that runs only when measurable evidence says the standard result may be wrong:

  no_detections   nothing was boxed on a photo large enough to hold a small bird
  weak_candidates a below-threshold box sits where no accepted box is (a possible missed or hidden chicken)
  small_boxes     the typical box is a small part of the photo (the 640 px resize shrinks small birds away)
  crowded         neighbouring boxes overlap a lot (one bird seen twice, or two birds merged into one box)
  at_group_limit  the count already equals the group limit, so a hidden extra bird must be ruled out

When a signal fires, the SAME model runs on overlapping native-resolution tiles (existing tiling, bounded by tile
count and a time budget). Recovery then does three things, all in original-image pixel coordinates:

  1. adds tile boxes that clear the normal confidence threshold (deduplicated against the standard pass),
  2. promotes a WEAK box only when an independent pass (a tile) also found a box at the same place, and
  3. never invents a box: nothing here comes from a language model or a guess.

Whatever is still uncertain afterwards is reported (`unresolved`), so the caller can ask for another scan instead
of asserting a count. Pure functions apart from the detector calls; no I/O.
"""
from __future__ import annotations

import dataclasses
import statistics

from .config import ScanParams
from .counting import overlap

REASONS = ("no_detections", "weak_candidates", "small_boxes", "crowded", "at_group_limit")


def _long_side(b: dict) -> float:
    return max(b["x2"] - b["x1"], b["y2"] - b["y1"])


def uncovered_weak(boxes: list[dict], weak: list[dict], params: ScanParams) -> list[dict]:
    """Weak boxes that do not belong to an accepted chicken (not mostly inside, not heavily overlapping one)."""
    out = []
    for w in weak:
        shared = [overlap(k, w) for k in boxes]
        if any(iou >= 0.3 or inside >= params.containment_suppress for iou, inside in shared):
            continue
        out.append(w)
    return out


def signals(boxes: list[dict], weak: list[dict], width: int, height: int, params: ScanParams) -> list[str]:
    """Why a second look is justified. Empty list = the standard result needs no help."""
    reasons: list[str] = []
    long_image = max(width, height)
    if not boxes and not weak:
        reasons.append("no_detections")
    if uncovered_weak(boxes, weak, params):
        reasons.append("weak_candidates")
    if boxes and statistics.median(_long_side(b) for b in boxes) < params.recovery_small_box_fraction * long_image:
        reasons.append("small_boxes")
    if any(overlap(a, b)[1] > params.recovery_crowd_overlap for i, a in enumerate(boxes) for b in boxes[i + 1:]):
        reasons.append("crowded")
    if len(boxes) >= params.max_group_size:
        reasons.append("at_group_limit")
    return reasons


def corroborated(weak: list[dict], independent: list[dict], params: ScanParams) -> list[tuple[dict, dict]]:
    """(weak box, independent box) pairs that agree on location: two separate passes saw a bird there."""
    pairs = []
    for w in weak:
        best = max(independent, key=lambda t: overlap(w, t)[0], default=None)
        if best is not None and overlap(w, best)[0] >= params.recovery_weak_iou:
            pairs.append((w, best))
    return pairs


def recover(image, boxes: list[dict], weak: list[dict], params: ScanParams, *, tiled_detector=None,
            merge=None, force_reasons: list[str] | None = None) -> tuple[list[dict], dict]:
    """Returns (boxes, info). `tiled_detector(image, params) -> (boxes, info)` and `merge(boxes, params)` default to
    the detector module's tiling; they are injectable so the logic can be tested without a model.

    `force_reasons` lets another verifier (the vision check) ask for a second look; it only adds a reason, so every
    bound (tile count, time budget, minimum image size) still applies and boxes still come from the detector."""
    from . import detector
    tiled_detector = tiled_detector or detector.detect_tiled
    merge = merge or detector.merge_boxes
    height, width = image.shape[:2]
    reasons = signals(boxes, weak, width, height, params) + [r for r in (force_reasons or [])]
    info = {"triggered": False, "reasons": reasons, "original_count": len(boxes), "tiles": 0, "added": 0,
            "promoted": 0, "timed_out": False, "refused": False, "skipped": None, "unresolved": []}
    if not reasons:
        return boxes, info
    if max(width, height) < params.recovery_min_side:
        info["skipped"] = "image_too_small_to_tile"
        info["unresolved"] = [r for r in reasons if r in ("weak_candidates", "at_group_limit", "vision_suspects_missed")]
        return boxes, info
    info["triggered"] = True
    # One tiled pass at the weak floor: confident tile boxes are added, weaker ones are used only as corroboration.
    floor = min(params.weak_floor, params.min_confidence)
    tiled, tinfo = tiled_detector(image, dataclasses.replace(params, min_confidence=floor))
    info.update(tiles=tinfo.get("tiles", 0), timed_out=bool(tinfo.get("timed_out")), refused=bool(tinfo.get("refused")))
    if not tiled:
        info["unresolved"] = [r for r in reasons if r in ("weak_candidates", "at_group_limit", "vision_suspects_missed")]
        return boxes, info
    strong_tiles = [t for t in tiled if t["confidence"] >= params.min_confidence]
    leftovers = [t for t in tiled if t["confidence"] < params.min_confidence]
    # A weak standard-pass box is promoted only when a weak tile box agrees with it: two independent looks.
    pending = uncovered_weak(boxes + strong_tiles, weak, params)
    promoted = [t for _, t in corroborated(pending, leftovers, params)]
    merged = merge(boxes + strong_tiles + promoted, params)
    info["promoted"] = sum(1 for p in promoted if any(overlap(p, m)[0] >= 0.5 for m in merged))
    info["added"] = max(0, len(merged) - len(boxes))
    still_weak = uncovered_weak(merged, [w for w in weak if w not in promoted], params)
    remaining = signals(merged, still_weak, width, height, params)
    info["unresolved"] = [r for r in remaining if r in ("weak_candidates", "at_group_limit")]
    return merged, info
