"""The ONE authoritative chicken count: raw detections -> filtering -> duplicate resolution -> verified instances.

Why this exists: the box detector is single-class ("most chicken-like thing"), so a drum, a weighing scale or a second
fragment of the same bird can arrive as a confident extra "chicken" and make a one-chicken photo look like several.
Evidence on 190 labelled photos showed that NO single local signal separates a stray box from a real second bird:
the chicken classifier scores young chicks 0.0 and a back view 0.1, while detector confidence of stray boxes reaches
0.79. So the policy is evidence-based and conservative, and it never just keeps the best box:

  1. Duplicate parts (a box mostly inside a stronger one) are already removed by the detector's own filter.
  2. A WEAK second box that the classifier also rejects is dropped as a background false positive (single scan only).
  3. A second box that is confident but classifier-negative, or that partly overlaps the first, is AMBIGUOUS:
     it is neither merged nor counted until a vision check (conditional, final photos only) says how many distinct
     physical chickens are present. If that check is unavailable or disagrees with confident local boxes, the count
     is reported as UNCERTAIN - never assumed to be one, never assumed to be several.
  4. Genuinely separate, confident, chicken-like boxes count as separate chickens, so real multi-bird photos still
     fail a single scan.

Live camera frames have no checker: ambiguity there keeps the previous behaviour (extra confident boxes count).
Multiple-chicken scans never discard weak boxes (the classifier is blind to distant flocks); they only report the
ambiguity.
"""
from __future__ import annotations

from typing import Callable

import numpy as np

from . import gate
from .config import ScanParams


def _area(b) -> float:
    return max(0.0, b["x2"] - b["x1"]) * max(0.0, b["y2"] - b["y1"])


def overlap(a: dict, b: dict) -> tuple[float, float]:
    """(IoU, intersection / smaller box)."""
    iw = min(a["x2"], b["x2"]) - max(a["x1"], b["x1"])
    ih = min(a["y2"], b["y2"]) - max(a["y1"], b["y1"])
    inter = max(0.0, iw) * max(0.0, ih)
    smaller = min(_area(a), _area(b)) or 1.0
    union = (_area(a) + _area(b) - inter) or 1.0
    return inter / union, inter / smaller


def _crop_score(image: np.ndarray, b: dict) -> float | None:
    """Classifier score for the box's crop, or None when the classifier is unavailable (unknown, never 'no')."""
    try:
        if not gate.available():
            return None
        x1, y1, x2, y2 = (int(max(0, v)) for v in (b["x1"], b["y1"], b["x2"], b["y2"]))
        crop = image[y1:y2, x1:x2]
        return None if crop.size == 0 else gate.chicken_score(crop)
    except Exception:  # noqa: BLE001 - supporting evidence only
        return None


def resolve(image: np.ndarray, boxes: list[dict], params: ScanParams, *, single: bool,
            checker: Callable[[bytes], dict | None] | None = None, image_bytes: bytes | None = None) -> tuple[list[dict], dict]:
    """boxes are best-first. Returns (boxes to use, info). info['state']: CLEAR | UNCERTAIN."""
    info = {"raw_boxes": len(boxes), "dropped": [], "ambiguous": [], "state": "CLEAR", "verified_by": "local",
            "vision": None}
    if len(boxes) <= 1:
        return boxes, info
    verified, ambiguous = [boxes[0]], []
    for b in boxes[1:]:
        weak = b["confidence"] < params.count_weak_below
        if not single and not weak:
            verified.append(b)                      # flocks: keep confident boxes, no per-box classifier cost
            continue
        score = _crop_score(image, b)
        negative = score is not None and score < params.gate_accept
        if single and weak and negative:
            info["dropped"].append({"reason": "background_false_positive", "confidence": round(b["confidence"], 3),
                                    "classifier": round(score, 3)})
            continue
        partial = any(overlap(k, b)[1] >= params.part_overlap and overlap(k, b)[0] < params.nms_iou for k in verified)
        if single and (negative or partial):
            ambiguous.append({"box": b, "why": "classifier_negative" if negative else "overlapping_boxes",
                              "classifier": None if score is None else round(score, 3)})
            continue
        verified.append(b)
    if not ambiguous:
        return verified, info
    info["ambiguous"] = [{"why": a["why"], "confidence": round(a["box"]["confidence"], 3), "classifier": a["classifier"]}
                         for a in ambiguous]
    extras = [a["box"] for a in ambiguous]
    if checker is None or image_bytes is None:
        info["state"] = "UNCERTAIN" if (checker is not None) else "CLEAR"
        info["verified_by"] = None
        return verified + extras, info             # live frame: previous behaviour, nothing hidden
    answer = None
    try:
        answer = checker(image_bytes)
    except Exception:  # noqa: BLE001 - verification is optional
        answer = None
    info["vision"] = None if answer is None else {k: answer.get(k) for k in ("count", "sources", "agree")}
    n = None if answer is None else answer.get("count")
    if n is None:
        info["state"] = "UNCERTAIN"                  # unavailable or the two verifiers disagree: do not guess
        info["verified_by"] = None
        return verified + extras, info
    if n == len(verified):
        info["dropped"] += [{"reason": "vision_confirmed_not_distinct", "confidence": round(e["confidence"], 3)} for e in extras]
        info["verified_by"] = "vision"
        return verified, info
    if n > len(verified):
        take = extras[: n - len(verified)]           # best-first: the most confident extras are the extra birds
        info["verified_by"] = "vision"
        return verified + take, info
    info["state"] = "UNCERTAIN"                      # fewer than the confident local boxes: do not override CV blindly
    info["verified_by"] = None
    return verified + extras, info
