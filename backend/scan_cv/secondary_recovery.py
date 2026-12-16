"""Turn secondary-vision PROPOSALS into verified chickens, or nothing.

Position in the pipeline (multiple-chicken photos only, after primary YOLO, weak-candidate verification and tiled recovery):

  proposals (secondary_vision.localize: where a missed chicken might be, pixel boxes in the analysed image)
    -> duplicate resolution against every decided box (an accepted chicken is never added twice)
    -> pathway A  targeted YOLO: the SAME loaded detector on an original-resolution crop around the proposal
    -> pathway B  vision-only (EXPERIMENTAL, off by default): the proposal box itself, no detector box in the region
    -> identity verification with the EXISTING validator (local classifier; optionally ONE batched call through the existing
       provider chain). Only VERIFIED_CHICKEN decisions are kept; everything else is reported and discarded.
    -> refinement (pathway A: the detector's own box; pathway B: a reliable mask extent), separate from the proposal

Hard rules enforced here: nothing is added because a model reported a count; a candidate is added only when the validator
verifies it; the detector score is never fabricated (a vision-only recovery carries confidence_source "none"); the original
proposal, the refined box and the final box are kept separately for audit. Never raises into the scan.
"""
from __future__ import annotations

import dataclasses
from typing import Callable

import numpy as np

from . import object_validation as ov
from .config import ScanParams
from .counting import overlap

PRIMARY = "primary_yolo"
TARGETED = "targeted_yolo_recovery"
VISION_ONLY = "independently_verified_vision_recovery"
SECONDARY = "secondary_vision_recovery"      # umbrella label for audit summaries


def _area(b: dict) -> float:
    return max(0.0, b["x2"] - b["x1"]) * max(0.0, b["y2"] - b["y1"])


def is_duplicate(box: dict, known: list[dict], params: ScanParams) -> bool:
    """True when `box` describes a chicken some decided box already covers. Overlapping DISTINCT chickens are not merged:
    containment only counts when the two boxes are also similar in size."""
    for k in known:
        iou, inside = overlap(k, box)
        small, big = sorted((_area(k), _area(box)))
        if iou >= 0.5 or (inside >= params.containment_suppress and big > 0 and small / big >= 0.6):
            return True
    return False


def region_for(box: dict, width: int, height: int, pad: float, min_pad_px: float = 32.0) -> tuple[int, int, int, int]:
    """Crop window around a proposal: bounded context on every side, clamped to the photo."""
    bw, bh = box["x2"] - box["x1"], box["y2"] - box["y1"]
    px, py = max(bw * pad, min_pad_px), max(bh * pad, min_pad_px)
    return (int(max(0, box["x1"] - px)), int(max(0, box["y1"] - py)),
            int(min(width, box["x2"] + px)), int(min(height, box["y2"] + py)))


def targeted_detection(image: np.ndarray, proposal: dict, params: ScanParams, detect: Callable | None = None) -> dict | None:
    """Pathway A. Run the already-loaded detector on an original-resolution crop around the proposal (the chicken now fills more
    of the 640 px model input) and keep the box that agrees with the proposal. Returns a box in ORIGINAL pixels with the detector's
    own score (measured on the crop), or None. The detector's threshold is not lowered for acceptance: a box under
    min_confidence is returned flagged `weak` and still needs identity verification."""
    from . import detector
    detect = detect or detector.detect
    h, w = image.shape[:2]
    rx1, ry1, rx2, ry2 = region_for(proposal, w, h, params.secondary_crop_pad)
    if rx2 - rx1 < 48 or ry2 - ry1 < 48:
        return None
    crop = image[ry1:ry2, rx1:rx2]
    floor = min(params.weak_floor, params.min_confidence)
    found = detect(crop, dataclasses.replace(params, min_confidence=floor))
    local = {"x1": proposal["x1"] - rx1, "y1": proposal["y1"] - ry1, "x2": proposal["x2"] - rx1, "y2": proposal["y2"] - ry1}
    best, best_score = None, 0.0
    for b in found:
        iou, inside = overlap(b, local)
        # agreement with the proposal: overlap, or the detector box sitting mostly inside it at a similar size
        agree = iou >= params.secondary_target_iou or (inside >= 0.8 and _area(b) >= 0.5 * _area(local))
        score = iou + 0.001 * b["confidence"]
        if agree and score > best_score:
            best, best_score = b, score
    if best is None:
        return None
    return {"x1": best["x1"] + rx1, "y1": best["y1"] + ry1, "x2": best["x2"] + rx1, "y2": best["y2"] + ry1,
            "confidence": float(best["confidence"]), "weak": best["confidence"] < params.min_confidence,
            "region": [rx1, ry1, rx2, ry2]}


def refine_by_mask(image: np.ndarray, box: dict, segment: Callable | None = None) -> dict | None:
    """Pathway B refinement: the extent of a RELIABLE instance mask, accepted only when it stays close to the proposal. Returns
    a refined pixel box or None (then the proposal itself is kept). Nothing is invented: no reliable mask, no refinement."""
    from . import segmentation
    segment = segment or segmentation.segment
    try:
        seg = segment(image, [dict(box, confidence=0.5)])[0]
    except Exception:  # noqa: BLE001
        return None
    if not seg or not seg.get("reliable") or not seg.get("contour_norm"):
        return None
    h, w = image.shape[:2]
    xs = [p[0] * w for p in seg["contour_norm"]]
    ys = [p[1] * h for p in seg["contour_norm"]]
    refined = {"x1": min(xs), "y1": min(ys), "x2": max(xs), "y2": max(ys)}
    if _area(refined) <= 0:
        return None
    iou, _ = overlap(refined, box)
    return refined if iou >= 0.5 else None


# ------------------------------------------------------------------------------------------------ activation
def activation(mode: str, outcome: ov.Outcome, weak: list[dict], recovery_info: dict | None, weak_check: dict | None,
               params: ScanParams) -> list[str]:
    """Why a whole-scene look is justified. [] = do not call the provider. `mode` is SECONDARY_VISION_MODE:
    "always" asks on every multiple-chicken scan (controlled group-verification runs); "adaptive" asks only on evidence."""
    if mode == "off":
        return []
    verified = len(outcome.of(ov.VERIFIED_CHICKEN))
    if verified > params.max_group_size:
        return []                         # already over the limit: nothing a missed chicken could change
    if mode == "always":
        return ["group_verification_mode"]
    reasons: list[str] = []
    if recovery_info and recovery_info.get("unresolved"):
        reasons.append("recovery_unresolved")
    if weak_check and weak_check.get("not_verified"):
        reasons.append("weak_candidate_unverified")
    if outcome.missed_suspected:
        reasons.append("provider_suspects_missed")
    if outcome.unresolved:
        reasons.append("unresolved_candidates")
    if verified >= params.secondary_adaptive_min_verified:
        # A detector miss leaves no local trace, so a group photo is itself the signal. Unvalidated: see the evaluation doc.
        reasons.append("group_photo_coverage_unverified")
    return reasons


# ------------------------------------------------------------------------------------------------ recovery
def recover(image: np.ndarray, outcome: ov.Outcome, weak: list[dict], params: ScanParams, localize: Callable[[np.ndarray, list[dict]], object],
            *, mode: str = "adaptive", ask: ov.Ask | None = None, recovery_info: dict | None = None, weak_check: dict | None = None,
            detect: Callable | None = None, segment: Callable | None = None) -> tuple[ov.Outcome, dict]:
    """`localize(image, known_pixel_boxes) -> secondary_vision.Localization`. Returns (outcome with any verified additions, audit info).
    `ask` is the existing per-candidate verifier; it is used ONLY when params.secondary_verify_with_chain is on."""
    info: dict = {"activated": False, "reasons": [], "status": "not_run", "added": 0, "proposals": [], "rejected_proposals": [],
                  "candidates": [], "advisory_visible_count": None, "scene_uncertain": None, "usage": {}}
    reasons = activation(mode, outcome, weak, recovery_info, weak_check, params)
    info["reasons"] = reasons
    if not reasons:
        info["skip_reason"] = f"no_trigger_in_{mode}_mode"
        return outcome, info
    info["activated"] = True
    accepted = outcome.accepted
    try:
        loc = localize(image, accepted)
    except Exception:  # noqa: BLE001 - a failing optional stage never blocks a scan
        info["status"] = "error"
        return outcome, info
    info.update(status=loc.status, usage=loc.usage, provider=loc.provider, model=loc.model)
    if not loc.ok:
        info["reason"] = loc.reason
        return outcome, info
    parsed = loc.parsed
    info.update(advisory_visible_count=parsed.visible_count, scene_uncertain=parsed.scene_uncertain,
                rejected_proposals=list(parsed.rejected))
    h, w = image.shape[:2]
    known = [d.box for d in outcome.decisions]          # accepted AND rejected: a rejected stand is not re-proposed
    fresh: list[dict] = []
    examined = 0
    for p in parsed.proposals:
        row = {"candidate_id": p.candidate_id, "visibility": p.visibility,
               "proposal_box": {k: round(v, 1) for k, v in p.box.items()}, "result": None}
        info["proposals"].append(row)
        if is_duplicate(p.box, known + fresh, params):
            row["result"] = "duplicate_of_existing"       # an accepted chicken again: costs no slot
            continue
        if examined >= params.secondary_max_candidates:
            row["result"] = "over_candidate_cap"
            continue
        examined += 1
        box = None
        if params.secondary_targeted_yolo:
            t = targeted_detection(image, p.box, params, detect)
            if t is not None and not is_duplicate(t, known + fresh, params):
                box = {**{k: t[k] for k in ("x1", "y1", "x2", "y2", "confidence")}, "recovery_source": TARGETED,
                       "confidence_source": "targeted_crop", "targeted_weak": t["weak"], "recovery_region": t["region"]}
                row["result"] = "targeted_box"
            elif t is not None:
                row["result"] = "duplicate_of_existing"
                continue
        if box is None and params.secondary_vision_only:
            refined = refine_by_mask(image, p.box, segment)
            final = refined or p.box
            if not is_duplicate(final, known + fresh, params):
                box = {**{k: final[k] for k in ("x1", "y1", "x2", "y2")}, "confidence": 0.0, "confidence_source": "none",
                       "recovery_source": VISION_ONLY, "refined_by": "mask" if refined else None}
                row["result"] = "vision_only_box"
        if box is None:
            row["result"] = row["result"] or "no_detector_box"
            continue
        box.update(secondary_candidate_id=p.candidate_id, proposal_box={k: round(v, 1) for k, v in p.box.items()})
        row["source"] = box["recovery_source"]
        fresh.append(box)
    if not fresh:
        return outcome, info
    second = ov.validate(image, fresh, params, ask if params.secondary_verify_with_chain else None, decided=outcome.decisions)
    kept = []
    for d in second.decisions:
        row = next((r for r in info["proposals"] if r.get("source") and d.box.get("secondary_candidate_id") == r["candidate_id"]), None)
        if d.state == ov.VERIFIED_CHICKEN:
            d.box["recovery_verified"] = True
            kept.append(d)
            info["added"] += 1
        if row is not None:
            row["result"] = "verified" if d.state == ov.VERIFIED_CHICKEN else "not_verified"
            row["verification"] = {"state": d.state, "source": d.source, "classifier": (d.evidence or {}).get("classifier")}
        info["candidates"].append({"candidate_id": d.candidate_id, "state": d.state, "source": d.box.get("recovery_source")})
    second.decisions = kept
    second.issues, second.vision_status = [], "not_needed"
    info["verification_calls"] = second.vision_calls
    return ov.merge_outcomes(outcome, second), info


__all__ = ["recover", "activation", "targeted_detection", "refine_by_mask", "is_duplicate", "region_for",
           "PRIMARY", "TARGETED", "VISION_ONLY", "SECONDARY"]
