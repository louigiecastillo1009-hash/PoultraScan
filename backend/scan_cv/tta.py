"""Test-time augmentation recovery: run the SAME loaded detector on rotated / flipped copies of the photo to find chickens the
standard orientation returns nothing for.

Why it exists: on real failure photos (top-down, head-down birds) the standard pass produced no box at all, even at the weak floor,
while a 90 / 180 degree rotated pass boxed the same bird with a normal score. Measured offline in scripts/evaluate_tta_offline.py.
Local compute only: no provider request, no quota.

Rules (same as every other recovery source):
  * the confidence threshold is NOT lowered for acceptance: a rotated-pass box under min_confidence needs a SECOND transform that
    agrees on location, otherwise it is discarded;
  * a TTA box is only a CANDIDATE: it goes through the existing identity validator (equipment rejection etc.) and is added only when
    verified; an unverified one is reported and never blocks the scan;
  * boxes are mapped back to the ORIGINAL image; duplicates of anything already decided (accepted or rejected) are dropped;
  * nothing is invented: every box comes from the detector. Disabled by default (SCAN_TTA_ENABLED).
"""
from __future__ import annotations

import dataclasses
from typing import Callable

import cv2
import numpy as np

from . import object_validation as ov
from .config import ScanParams
from .counting import overlap

TTA_SOURCE = "tta_recovery"
TRANSFORMS = ("rot90ccw", "rot90cw", "rot180", "hflip")      # order = priority when the time budget is short

_FORWARD = {
    "hflip": lambda i: cv2.flip(i, 1),
    "rot90cw": lambda i: cv2.rotate(i, cv2.ROTATE_90_CLOCKWISE),
    "rot180": lambda i: cv2.rotate(i, cv2.ROTATE_180),
    "rot90ccw": lambda i: cv2.rotate(i, cv2.ROTATE_90_COUNTERCLOCKWISE),
}


def map_back(b: dict, transform: str, width: int, height: int) -> dict:
    """Box from the transformed image to the ORIGINAL (width x height) image. Exactly invertible; tested per transform."""
    x1, y1, x2, y2 = b["x1"], b["y1"], b["x2"], b["y2"]
    if transform == "hflip":
        nx1, ny1, nx2, ny2 = width - x2, y1, width - x1, y2
    elif transform == "rot180":
        nx1, ny1, nx2, ny2 = width - x2, height - y2, width - x1, height - y1
    elif transform == "rot90cw":            # original (x, y) -> (height - y, x), so x = y', y = height - x'
        nx1, ny1, nx2, ny2 = y1, height - x2, y2, height - x1
    elif transform == "rot90ccw":           # original (x, y) -> (y, width - x), so x = width - y', y = x'
        nx1, ny1, nx2, ny2 = width - y2, x1, width - y1, x2
    else:
        raise ValueError(f"unknown transform {transform!r}")
    return {**b, "x1": float(max(0, nx1)), "y1": float(max(0, ny1)), "x2": float(min(width, nx2)), "y2": float(min(height, ny2))}


def transformed_boxes(image: np.ndarray, params: ScanParams, detect: Callable | None = None,
                      transforms: tuple[str, ...] = TRANSFORMS) -> list[dict]:
    """Detector boxes (at the weak floor) from each transformed copy, mapped back to the original image."""
    from . import detector
    detect = detect or detector.detect
    h, w = image.shape[:2]
    floor = dataclasses.replace(params, min_confidence=min(params.weak_floor, params.min_confidence))
    out: list[dict] = []
    for name in transforms:
        for b in detect(_FORWARD[name](image), floor):
            out.append({**map_back(b, name, w, h), "tta_transform": name})
    return out


def candidates(found: list[dict], known: list[dict], params: ScanParams, merge: Callable | None = None) -> list[dict]:
    """Strong boxes pass; weak boxes need a second transform that agrees; everything already decided is dropped; one bird seen
    through several transforms becomes one candidate."""
    from . import detector
    merge = merge or detector.merge_boxes
    strong = [b for b in found if b["confidence"] >= params.min_confidence]
    weak = [b for b in found if b["confidence"] < params.min_confidence]
    corroborated = [w for w in weak
                    if any(o["tta_transform"] != w["tta_transform"] and overlap(w, o)[0] >= params.recovery_weak_iou
                           for o in found if o is not w)]
    pool = merge(strong + corroborated, params) if (strong or corroborated) else []
    fresh = []
    for b in pool:
        if any(overlap(k, b)[0] >= 0.5 or overlap(k, b)[1] >= params.containment_suppress for k in known + fresh):
            continue
        fresh.append(b)
    return fresh


def recover(image: np.ndarray, outcome: ov.Outcome, params: ScanParams, *, ask: ov.Ask | None = None, detect: Callable | None = None,
            merge: Callable | None = None, transforms: tuple[str, ...] = TRANSFORMS) -> tuple[ov.Outcome, dict]:
    """Returns (outcome with verified additions, audit). `ask` is used only when params.secondary_verify_with_chain is on (one
    batched call through the existing provider chain); otherwise identity is settled by the on-device classifier alone."""
    info = {"ran": False, "transforms": list(transforms), "found": 0, "candidates": 0, "added": 0, "rows": []}
    try:
        found = transformed_boxes(image, params, detect, transforms)
    except Exception:  # noqa: BLE001 - optional stage: a failure leaves the scan as it was
        info["error"] = True
        return outcome, info
    info.update(ran=True, found=len(found))
    fresh = candidates(found, [d.box for d in outcome.decisions], params, merge)
    info["candidates"] = len(fresh)
    if not fresh:
        return outcome, info
    fresh = sorted(fresh, key=lambda b: -b["confidence"])[: params.secondary_max_candidates]
    for b in fresh:
        b.update(recovery_source=TTA_SOURCE, confidence_source="tta_pass")
    second = ov.validate(image, fresh, params, ask if params.secondary_verify_with_chain else None, decided=outcome.decisions)
    kept = []
    for d in second.decisions:
        info["rows"].append({"candidate_id": d.candidate_id, "state": d.state, "transform": d.box.get("tta_transform"),
                             "score": round(float(d.box["confidence"]), 3), "source": d.source})
        if d.state == ov.VERIFIED_CHICKEN:
            d.box["recovery_verified"] = True
            kept.append(d)
            info["added"] += 1
    second.decisions, second.issues, second.vision_status = kept, [], "not_needed"
    return ov.merge_outcomes(outcome, second), info


__all__ = ["recover", "map_back", "transformed_boxes", "candidates", "TTA_SOURCE", "TRANSFORMS"]
