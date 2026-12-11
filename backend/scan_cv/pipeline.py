"""Shared scan pipeline for both modes. Mode only changes the eligibility rules."""
from __future__ import annotations

from .calibration import calibrate
from .config import ScanParams, load_params
from .detector import detect, enhance
from .features import extract_features
from .quality import decode_image, measure_quality
from .validation import validate_detections
from .weight_model import predict_weight

SINGLE, MULTIPLE = "single", "multiple"


def guidance(mode: str, quality: dict, detections: list[dict], calibration: dict) -> dict:
    """One actionable instruction plus whether capture is allowed."""
    n = len(detections)
    if "BLURRY" in quality["issues"]:
        return {"code": "HOLD_STEADY", "message": "Hold your camera steady (image is blurry).", "can_capture": False}
    if "TOO_DARK" in quality["issues"] or "TOO_BRIGHT" in quality["issues"]:
        return {"code": "IMPROVE_LIGHTING", "message": "Improve lighting.", "can_capture": False}
    if n == 0:
        return {"code": "NO_CHICKEN", "message": "No chicken detected.", "can_capture": False}
    if mode == SINGLE and n > 1:
        return {"code": "MULTIPLE_DETECTED",
                "message": f"{n} chickens detected. Use Multiple Chicken Scan, or frame one chicken.",
                "can_capture": False}
    if all(d.get("count_only") for d in detections):
        return {"code": "COUNT_ONLY", "can_capture": False, "count": n,
                "message": f"Counted {n} chicken{'s' if n != 1 else ''}. Too small for weight or health checks; move closer for those."}
    if not any(d["valid"] for d in detections):
        first = detections[0]
        return {"code": first["validation_status"], "message": first["message"], "can_capture": False}
    result = {"code": "READY", "message": "Ready to scan.", "can_capture": True}
    if not calibration.get("available"):
        result["note"] = "Calibration required for a measured weight: legacy estimates stay unverified."
    return result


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


def analyze(image_bytes: bytes, mode: str, params: ScanParams | None = None,
            enhanced: bool | None = None) -> dict:
    params = params or load_params()
    image = decode_image(image_bytes)
    h, w = image.shape[:2]
    quality = measure_quality(image, params)
    calibration = calibrate(image, params)
    boxes, ignored = detect(image, params), 0
    # One chicken is the point of a single scan: tiling is for flocks and large photos only.
    boxes, detection_info = enhance(image, boxes, params, enhanced if mode == MULTIPLE else False)
    if mode == SINGLE:
        boxes, ignored = drop_weak_when_confident(boxes, params)
    detections = validate_detections(boxes, w, h, calibration, params)

    for d in detections:
        feats = extract_features(d, calibration)
        d["features"] = feats
        if d["valid"]:
            weight = predict_weight(feats)
        else:
            weight = {"weight_kg": None, "method": "unavailable", "model_version": None, "reason": "NOT_VALID"}
        d["weight"] = weight
        if not d["valid"]:
            d["weight_eligibility"] = "INELIGIBLE"
        elif weight["weight_kg"] is not None:
            d["weight_eligibility"] = "ELIGIBLE"
        elif not calibration.get("available"):
            d["weight_eligibility"] = "CALIBRATION_UNAVAILABLE"
        else:
            d["weight_eligibility"] = "MODEL_UNAVAILABLE"

    if mode == SINGLE:
        accepted = quality["ok"] and len(detections) == 1 and detections[0]["valid"]
    else:
        accepted = quality["ok"] and any(d["valid"] for d in detections)
    return {
        "mode": mode, "image_width": w, "image_height": h,
        "total_detected": len(detections),
        "valid_count": sum(d["valid"] for d in detections),
        "weight_eligible_count": sum(d["weight_eligibility"] == "ELIGIBLE" for d in detections),
        "needs_rescan_count": sum(not d["valid"] for d in detections),
        "detections": detections, "quality": quality, "calibration": calibration,
        "guidance": guidance(mode, quality, detections, calibration), "accepted": accepted,
        "legacy_fallback": bool(
            mode == MULTIPLE and not detections and quality["ok"]
            and params.allow_legacy_detector_fallback
        ),
        "detection_mode": detection_info,
        "ignored_low_confidence": ignored,  # single mode: weak boxes beside a confident chicken
        "distance_cm": None,  # never reported: no camera intrinsics to support it
    }
