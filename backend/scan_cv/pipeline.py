"""Shared scan pipeline for both modes. Mode only changes the eligibility rules."""
from __future__ import annotations

import dataclasses
from typing import Callable

import numpy as np

from . import counting, gate, object_validation, recovery, secondary_recovery, segmentation, tta
from .calibration import calibrate
from .config import ScanParams, load_params
from .detector import detect, enhance, model_info
from .enrich import enrich_detections
from .features import extract_features
from .quality import decode_image, measure_quality
from .recognition import Evidence, local_verdict, settle
from .validation import flock_region, validate_detections
from utils.user_messages import SCAN_MESSAGES, UPLOAD_MESSAGES
from .weight_model import predict_weight

SINGLE, MULTIPLE = "single", "multiple"


# Which failing detection to explain first when there are several: a bird that is cut off matters more
# than ordinary "closer / farther" feedback, which matters more than a weak detection.
_PRIORITY = {"PARTIALLY_VISIBLE": 0, "OBSTRUCTED": 1, "INSUFFICIENT_FRAMING": 2, "TOO_CLOSE": 2,
             "TOO_FAR": 2, "LOW_CONFIDENCE": 3, "COUNT_ONLY": 4}


def _upload_text(code: str, fallback: str) -> str:
    return UPLOAD_MESSAGES.get(code, fallback)


def guidance(mode: str, quality: dict, detections: list[dict], calibration: dict) -> dict:
    """One actionable instruction plus whether capture is allowed.

    `message` is worded for the live camera, `upload_message` for a photo already taken. `severity` is
    "ok" | "blocking" so the app can tell a problem from a pass; `framing` ("small" | "large" | "cut")
    says WHICH framing problem it is, so the app never has to guess from a generic code.
    """
    n = len(detections)

    def block(code, message, upload_key=None, **extra):
        return {"code": code, "message": message, "upload_message": _upload_text(upload_key or code, message),
                "can_capture": False, "severity": "blocking", **extra}

    if "BLURRY" in quality["issues"]:
        return block("HOLD_STEADY", SCAN_MESSAGES["BLURRY"], "BLURRY")
    if "TOO_DARK" in quality["issues"]:
        return block("IMPROVE_LIGHTING", SCAN_MESSAGES["LIGHTING"], "LIGHTING")
    if "TOO_BRIGHT" in quality["issues"]:
        return block("IMPROVE_LIGHTING", SCAN_MESSAGES["TOO_BRIGHT"], "TOO_BRIGHT")
    if n == 0:
        return block("NO_CHICKEN", SCAN_MESSAGES["NO_CHICKEN"])
    if mode == SINGLE and n > 1:
        return block("MULTIPLE_DETECTED", SCAN_MESSAGES["MULTIPLE_SINGLE"], "MULTIPLE_SINGLE")
    if all(d.get("count_only") for d in detections):
        return block("COUNT_ONLY", f"Counted {n} chicken{'s' if n != 1 else ''}. Move closer for weight and health checks.",
                     "COUNT_ONLY", count=n, framing="small")
    if not any(d["valid"] for d in detections):
        failing = sorted(detections, key=lambda d: (_PRIORITY.get(d["validation_status"], 9), -(d.get("confidence") or 0)))
        first = failing[0]
        others = sorted({d["validation_status"] for d in failing[1:]} - {first["validation_status"]})
        return block(first["validation_status"], first["message"], framing=first.get("framing"),
                     upload_message=first.get("upload_message") or _upload_text(first["validation_status"], first["message"]),
                     details=others)
    result = {"code": "READY", "message": SCAN_MESSAGES["READY"], "upload_message": UPLOAD_MESSAGES["READY"],
              "can_capture": True, "severity": "ok"}
    if not calibration.get("available"):
        result["note"] = "Place the measurement marker beside the chicken for a measured weight."
    if any(d.get("framing_advisory") for d in detections):   # advisory only: these birds proceed
        result["advisory"] = "Move slightly closer for a clearer estimate."
    if any(d.get("visibility_advisory") for d in detections):
        # Advisory only: a bird touching the edge still gets an approximate estimate; the tip says how to improve it.
        result["visibility_advisory"] = "Part of a chicken touches the edge of the photo. Keep it fully in view for a better estimate."
    return result


def whole_photo_detection(width: int, height: int) -> dict:
    """A region covering the whole photo, used ONLY when the vision check confirmed a single chicken
    that the box detector could not locate. It is labelled as such (box_source), carries no confidence
    and no measurements, and is not drawn: nothing here pretends to be a detected chicken box."""
    full = {"x": 0.0, "y": 0.0, "width": float(width), "height": float(height)}
    norm = {"x": 0.0, "y": 0.0, "width": 1.0, "height": 1.0}
    return {
        "detection_id": 1, "confidence": None, "bounding_box": full, "box_norm": norm, "display_box_norm": norm,
        "count_only": False, "area_fraction": 1.0, "body_visibility": 1.0, "overlap_fraction": 0.0,
        "validation_status": "AI_CONFIRMED", "valid": True, "framing": None, "box_source": "photo",
        "message": SCAN_MESSAGES["READY"],
        "candidate_id": None, "verification": {"state": object_validation.VERIFIED_CHICKEN, "source": "photo_vision"},
    }


def attach_segmentation(image, boxes: list[dict], detections: list[dict], calibration: dict) -> None:
    """detections[i] was built from boxes[i], so mask i is the same chicken as box i by construction."""
    if len(boxes) != len(detections) or any(d.get("box_source") == "photo" for d in detections):
        return
    for d, seg in zip(detections, segmentation.segment(image, boxes)):
        if seg is None:
            continue
        d["segmentation"] = seg
        if not seg.get("reliable"):
            continue
        mask_features = {k: seg[k] for k in ("mask_area_px", "oriented_length_px", "oriented_width_px",
                                             "length_to_width", "solidity")}
        if calibration.get("available"):          # centimetres only with a real marker scale (plane caveat applies)
            s = calibration["px_per_cm"]
            mask_features.update(oriented_length_cm=round(seg["oriented_length_px"] / s, 1),
                                 oriented_width_cm=round(seg["oriented_width_px"] / s, 1),
                                 mask_area_cm2=round(seg["mask_area_px"] / (s * s), 1))
        d["features"]["mask"] = mask_features


def recognise(image, image_bytes: bytes, boxes: list[dict], weak: list[dict], quality: dict,
              params: ScanParams, verifier) -> tuple[list[dict], dict]:
    """Decide whether the photo shows a chicken. Returns (boxes to keep, recognition summary)."""
    evidence = Evidence(
        strong_boxes=len(boxes), weak_boxes=len(weak),
        detector_top=max((b["confidence"] for b in boxes + weak), default=0.0),
        gate_whole=gate.chicken_score(image), gate_crop=gate.best_crop_score(image, boxes),
    )
    local = local_verdict(evidence, params.gate_accept)
    answer = None
    ask = (params.ai_verification and quality["ok"] and local.state == "UNCERTAIN"
           and (local.reason != "no_evidence" or params.ai_verify_no_evidence))
    if ask:
        answer = verifier(image_bytes)
    settled = settle(local, answer, asked=bool(ask))
    summary = {**settled, "local": local.state, "evidence": evidence.to_public(), "ai_asked": bool(ask)}

    if settled["verdict"] == "NO_CHICKEN":
        return [], summary
    if settled["verdict"] == "CONFIRMED" and settled["source"] == "ai" and not boxes:
        if (answer.get("count") or 1) > 1:
            # Several chickens but nothing to box them with: a count alone is not a scan.
            summary["verdict"] = "UNCONFIRMED"
            summary["reason"] = "ai_count_without_boxes"
    return boxes, summary


def drop_weak_when_confident(boxes: list[dict], params: ScanParams) -> tuple[list[dict], int]:
    """Single-chicken scan only: ignore sub-threshold boxes when a confident bird is present.

    A box between min_confidence and low_confidence_below next to a confident chicken is usually a
    fragment, shadow or reflection; counting it produced "2 chickens detected" for one bird. Two
    confident boxes are still two chickens and still block the scan, and when NO box is confident
    nothing is dropped, so a weak-only scene is reported as low confidence rather than ignored.
    """
    strong = [b for b in boxes if b["confidence"] >= params.low_confidence_below]
    if not strong or len(strong) == len(boxes):
        return boxes, 0
    return strong, len(boxes) - len(strong)


def group_limit(count: int, params: ScanParams) -> dict:
    """The application-level batch rule, applied to the FULL detection count (the detector is never truncated)."""
    return {"max": params.max_group_size, "detected": count, "exceeded": count > params.max_group_size}


def verify_group_count(checker, image_bytes: bytes, local_count: int, unresolved: list[str], params: ScanParams) -> dict | None:
    """Ask the vision chain for a count ONLY when recovery left the count in doubt. The answer is a verification
    signal: it can request a rescan or a smaller group, but it never adds a chicken (no region, no chicken)."""
    if checker is None or not unresolved:
        return None
    try:
        answer = checker(image_bytes)
    except Exception:  # noqa: BLE001 - optional evidence; failure leaves the local count as it is
        return None
    n = answer.get("count") if isinstance(answer, dict) else None
    if not isinstance(n, int):
        return {"local": local_count, "ai": None, "agree": None, "reasons": unresolved}
    return {"local": local_count, "ai": n, "agree": n == local_count, "reasons": unresolved,
            "sources": answer.get("sources")}


def object_recognition(boxes: list[dict], weak: list[dict], outcome) -> dict:
    """Recognition summary when the per-candidate validator decided (it replaces the photo-level guess)."""
    asked = outcome.vision_calls > 0
    evidence = Evidence(strong_boxes=len(boxes), weak_boxes=len(weak), detector_top=max((b["confidence"] for b in boxes), default=0.0),
                        gate_whole=None, gate_crop=None).to_public()
    if boxes and not outcome.unresolved:
        verdict, reason = "CONFIRMED", "candidates_verified"
    else:
        verdict, reason = "UNCONFIRMED", "unverified_candidates"
    return {"verdict": verdict, "source": "object_validation", "reason": reason, "ai_needed": asked,
            "local": "CONFIRMED" if verdict == "CONFIRMED" else "UNCERTAIN", "evidence": evidence, "ai_asked": asked}


def analyze(image_bytes: bytes, mode: str, params: ScanParams | None = None,
            enhanced: bool | None = None, verifier: Callable[[bytes], dict | None] | None = None,
            count_checker: Callable[[bytes], dict | None] | None = None,
            object_verifier: object_validation.Ask | None = None,
            secondary_localizer: Callable[[np.ndarray, list[dict]], object] | None = None, secondary_mode: str = "adaptive",
            secondary_skip_reason: str | None = None) -> dict:
    """`object_verifier` (final photos) enables per-candidate chicken verification: no box reaches weight, health
    or persistence unless it was verified as an actual chicken. Live frames never pass it: their boxes are provisional."""
    params = params or load_params()
    image = decode_image(image_bytes)
    h, w = image.shape[:2]
    quality = measure_quality(image, params)
    calibration = calibrate(image, params)
    # Final-photo checks ask "is it really a chicken?" (`verifier` given): detect from a lower floor once,
    # keep the confident boxes as before and use the rest only as weak evidence. Live frames skip this.
    weak: list[dict] = []
    if verifier is not None:
        raw = detect(image, dataclasses.replace(params, min_confidence=min(params.weak_floor, params.min_confidence)))
        boxes = [b for b in raw if b["confidence"] >= params.min_confidence]
        weak = [b for b in raw if b["confidence"] < params.min_confidence]
        ignored = 0
    else:
        boxes, ignored = detect(image, params), 0
    original_detected = len(boxes)
    recovery_info = None
    # One chicken is the point of a single scan: tiling is for flocks and large photos only.
    if mode == MULTIPLE and verifier is not None and params.recovery_enabled and enhanced is not True:
        # Evidence-driven second look (bounded): tiles + corroborated weak boxes, only when a miss is suspected.
        boxes, recovery_info = recovery.recover(image, boxes, weak, params)
        detection_info = {"mode": "recovery" if recovery_info["triggered"] else "standard",
                          "tiles": recovery_info["tiles"], "reason": ",".join(recovery_info["reasons"]) or None,
                          "timed_out": recovery_info["timed_out"], "refused": recovery_info["refused"]}
    else:
        boxes, detection_info = enhance(image, boxes, params, enhanced if mode == MULTIPLE else False)
    recovered_detected = len(boxes)
    recognition = None
    if mode == SINGLE:
        boxes, ignored = drop_weak_when_confident(boxes, params)
    # The one authoritative count: duplicates, background boxes and ambiguous extras are resolved here, once.
    boxes, count_info = counting.resolve(image, boxes, params, single=(mode == SINGLE),
                                         checker=count_checker if verifier is not None else None, image_bytes=image_bytes)
    outcome = object_recovery = weak_check = secondary_info = tta_info = None
    secondary_possible = mode == MULTIPLE and secondary_localizer is not None and enhanced is not True
    tta_possible = mode == MULTIPLE and params.tta_enabled and enhanced is not True
    if verifier is not None and object_verifier is not None and params.object_validation and (boxes or secondary_possible or tta_possible):
        # Object identity first: a detector box is only a CANDIDATE until it is verified as a chicken.
        outcome = object_validation.validate(image, boxes, params, object_verifier)
        if (outcome.missed_suspected and mode == MULTIPLE and params.recovery_enabled and enhanced is not True
                and not (recovery_info and recovery_info["triggered"])):
            outcome, object_recovery = object_validation.recover_missed(image, outcome, weak, params, object_verifier)
        if mode == MULTIPLE and params.weak_verification and weak and enhanced is not True:
            outcome, weak_check = object_validation.verify_weak(image, outcome, weak, params)
        if tta_possible and (not outcome.accepted or secondary_recovery.activation("adaptive", outcome, weak, recovery_info, weak_check, params)):
            # Rotated / flipped passes of the same detector (local compute, no provider): candidates only, verified like any other.
            outcome, tta_info = tta.recover(image, outcome, params, ask=object_verifier)
        if secondary_possible:
            # Whole-scene localization by a vision model: proposals only; the validator decides what becomes a chicken.
            outcome, secondary_info = secondary_recovery.recover(
                image, outcome, weak, params, secondary_localizer, mode=secondary_mode, ask=object_verifier,
                recovery_info=recovery_info, weak_check=weak_check)
        boxes = sorted(outcome.accepted, key=lambda b: -b["confidence"])
        recognition = object_recognition(boxes, weak, outcome)
        if not boxes and not outcome.unresolved:
            # Every candidate was rejected or dropped: fall back to the whole-photo recognition on zero boxes.
            boxes, recognition = recognise(image, image_bytes, [], weak, quality, params, verifier)
            recognition["rejected_candidates"] = len(outcome.of(object_validation.NOT_CHICKEN))
    elif verifier is not None:
        boxes, recognition = recognise(image, image_bytes, boxes, weak, quality, params, verifier)
    if secondary_info is None:
        # The audit always says why the whole-scene look did not run (a configured flag alone proves nothing about a scan).
        secondary_info = {"activated": False, "status": "skipped", "added": 0, "skip_reason": (
            "single_chicken_scan" if mode != MULTIPLE else "enhanced_pass" if enhanced is True
            else (secondary_skip_reason or "disabled") if secondary_localizer is None
            else "object_validation_inactive")}
    detections = validate_detections(boxes, w, h, calibration, params, group=(mode == MULTIPLE))
    by_id = {d.candidate_id: d for d in (outcome.decisions if outcome else [])}
    for d, b in zip(detections, boxes):                  # internal ids survive reindexing (detection_id is 1..n)
        d["candidate_id"] = b.get("candidate_id")
        d["verification"] = object_validation.to_public_state(by_id.get(b.get("candidate_id")))
    if recognition and recognition["verdict"] == "CONFIRMED" and not detections:
        detections = [whole_photo_detection(w, h)]   # the vision check saw a chicken the detector could not box

    enrichment = None
    for d in detections:
        if d.get("box_source") == "photo":
            # Whole-photo region from the vision check: recognised, but nothing here can be measured.
            d["features"] = {"box_long_px": None, "box_short_px": None, "box_area_px": None, "aspect_ratio": None,
                             "body_length_cm": None, "body_width_cm": None, "body_area_cm2": None, "scale_method": None}
            d["weight"] = {"weight_kg": None, "method": "unavailable", "model_version": None, "reason": "NOT_MEASURABLE"}
            d["weight_eligibility"] = "INELIGIBLE"
            continue
        feats = extract_features(d, calibration)
        # Geometry eligibility is separate from visual eligibility. A bird that touches the frame edge may still be assessed
        # visually, but its box under-measures the body, so no calibrated centimetres or calibrated weight come from it.
        clipped_geometry = d["valid"] and not (d.get("visibility") or {}).get("geometry_eligible", True)
        if clipped_geometry:
            feats.update(body_length_cm=None, body_width_cm=None, body_area_cm2=None, scale_method=None)
        d["features"] = feats
        if clipped_geometry:
            weight = {"weight_kg": None, "method": "unavailable", "model_version": None, "reason": "EDGE_CLIPPED_GEOMETRY"}
        elif d["valid"]:
            weight = predict_weight(feats)
        else:
            weight = {"weight_kg": None, "method": "unavailable", "model_version": None, "reason": "NOT_VALID"}
        d["weight"] = weight
        if not d["valid"]:
            d["weight_eligibility"] = "INELIGIBLE"
        elif clipped_geometry:
            d["weight_eligibility"] = "GEOMETRY_EDGE_CLIPPED"       # visual estimate allowed, calibrated geometry is not
        elif weight["weight_kg"] is not None:
            d["weight_eligibility"] = "ELIGIBLE"
        elif not calibration.get("available"):
            d["weight_eligibility"] = "CALIBRATION_UNAVAILABLE"
        else:
            d["weight_eligibility"] = "MODEL_UNAVAILABLE"

    # Instance masks: submitted photos only, and only for photos that will actually be scanned. Pixel/ratio
    # features for the backend; the boxes the app draws are untouched.
    if verifier is not None and params.segmentation and detections and quality["ok"]             and not (recognition and recognition["verdict"] != "CONFIRMED"):
        attach_segmentation(image, boxes, detections, calibration)
        try:                                          # optional geometry / depth / landmark evidence
            enrichment = enrich_detections(image, detections, calibration)
        except Exception:                             # never let an optional component break the scan
            enrichment = {"error": True}

    group = group_limit(len(detections), params)
    count_check = None
    if mode == MULTIPLE and recovery_info and recovery_info["unresolved"] and quality["ok"] and not group["exceeded"]:
        count_check = verify_group_count(count_checker if verifier is not None else None, image_bytes,
                                         len(detections), recovery_info["unresolved"], params)
    ai_count = count_check["ai"] if count_check else None
    ai_over_limit = isinstance(ai_count, int) and ai_count > params.max_group_size
    possible_missed = isinstance(ai_count, int) and ai_count > len(detections) and not ai_over_limit
    unverified = bool(outcome and outcome.unresolved)   # candidates that could not be settled block the scan
    if outcome and outcome.missed_suspected and not (object_recovery or {}).get("validated_new"):
        possible_missed = True                          # the vision model saw an unboxed chicken recovery did not find
    if weak_check and weak_check["not_verified"]:
        possible_missed = True                          # a weak candidate nothing could verify: say so, never add it
    count_uncertain = count_info["state"] == "UNCERTAIN" and mode == SINGLE and len(detections) > 1
    if mode == SINGLE:
        accepted = quality["ok"] and len(detections) == 1 and detections[0]["valid"] and not count_uncertain
    else:
        accepted = quality["ok"] and any(d["valid"] for d in detections)
    verdict = recognition["verdict"] if recognition else None
    if verdict in ("UNCONFIRMED", "NO_CHICKEN") or unverified:
        accepted = False
    too_many = mode == MULTIPLE and (group["exceeded"] or ai_over_limit)
    # A live frame's boxes are provisional candidates: a few extra (six chickens and a bucket) must not stop the
    # capture that will be verified. Only a frame too crowded to verify is refused before verification.
    needs_check = (verifier is None and too_many and not ai_over_limit and len(detections) <= params.live_candidate_limit)
    if needs_check:
        too_many = False
    if too_many:
        accepted = False
    guide = guidance(mode, quality, detections, calibration)
    if count_uncertain and quality["ok"] and verdict not in ("UNCONFIRMED", "NO_CHICKEN"):
        guide = {"code": "COUNT_UNCERTAIN", "message": SCAN_MESSAGES["COUNT_UNCERTAIN"],
                 "upload_message": UPLOAD_MESSAGES["COUNT_UNCERTAIN"], "can_capture": False, "severity": "blocking"}
    if too_many and quality["ok"] and verdict not in ("UNCONFIRMED", "NO_CHICKEN"):
        text = SCAN_MESSAGES["TOO_MANY"].format(max=params.max_group_size)
        guide = {"code": "TOO_MANY_CHICKENS", "message": text,
                 "upload_message": UPLOAD_MESSAGES["TOO_MANY"].format(max=params.max_group_size),
                 "can_capture": False, "severity": "blocking", "max_group_size": params.max_group_size}
    elif needs_check:
        guide = {**guide, "notice": SCAN_MESSAGES["NEEDS_CHECK"], "notice_code": "NEEDS_VERIFICATION"}
    elif possible_missed and accepted:
        guide = {**guide, "notice": SCAN_MESSAGES["POSSIBLE_MISSED"], "notice_code": "POSSIBLE_MISSED"}
    if verdict == "UNCONFIRMED" and quality["ok"]:
        guide = {"code": "UNCONFIRMED", "message": SCAN_MESSAGES["UNCONFIRMED"],
                 "upload_message": UPLOAD_MESSAGES["UNCONFIRMED"], "can_capture": False, "severity": "blocking"}
    if unverified and quality["ok"] and not too_many:
        # Not "no chicken" and not "a chicken": an object we could not identify. Never finalise a count around it.
        guide = {"code": "UNVERIFIED_OBJECTS", "message": SCAN_MESSAGES["UNVERIFIED"],
                 "upload_message": UPLOAD_MESSAGES["UNVERIFIED"], "can_capture": False, "severity": "blocking"}
    return {
        "mode": mode, "image_width": w, "image_height": h,
        "flock_region": flock_region(detections, w, h) if mode == MULTIPLE else None,
        "total_detected": len(detections),
        "valid_count": sum(d["valid"] for d in detections),
        "weight_eligible_count": sum(d["weight_eligibility"] == "ELIGIBLE" for d in detections),
        "needs_rescan_count": sum(not d["valid"] for d in detections),
        "detections": detections, "quality": quality, "calibration": calibration,
        "guidance": guide, "accepted": accepted,
        "recognition": recognition,
        "enrichment": enrichment,
        # Superseded by the recognition check on final photos; still honoured for plain live frames.
        "legacy_fallback": bool(
            verifier is None and mode == MULTIPLE and not detections and quality["ok"]
            and params.allow_legacy_detector_fallback
        ),
        "detection_mode": detection_info,
        "count_resolution": count_info,     # how the verified count was reached (no AI unless an ambiguity needed it)
        "group_limit": group,
        "object_validation": ({**outcome.summary(), "recovery": object_recovery} if outcome else {"active": False}),
        "count_audit": {"original_detected": original_detected, "recovered_detected": recovered_detected,
                        "verified_detected": len(detections), "user_confirmed": None, "analyzed": None,
                        "recovery": recovery_info, "ai_check": count_check, "weak_verification": weak_check,
                        "secondary_vision": secondary_info, "tta": tta_info,
                        "object_validation": ({**outcome.summary(), "recovery": object_recovery} if outcome else None),
                        "detector": {k: v for k, v in model_info().items() if k in ("mode", "version", "file")}},
        "ignored_low_confidence": ignored,  # single mode: weak boxes beside a confident chicken
        "distance_cm": None,  # never reported: no camera intrinsics to support it
    }
