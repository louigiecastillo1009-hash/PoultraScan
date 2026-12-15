"""Why a weight / oil value is (not) available, as structured, user-presentable reasons.

Derived from stored state, so it also works for scans saved before this existed. Technical detail
goes to logs; the messages here are what a farmer sees. Nothing here produces a number.
"""
from __future__ import annotations

from scan_cv.weight_model import load_model
from utils.user_messages import SCALE_ACTION, WEIGHT_HINTS, WEIGHT_OIL_REASONS  # noqa: F401

_REASONS = WEIGHT_OIL_REASONS   # wording lives in utils/user_messages.py


def _reason(code: str) -> dict:
    message, action = _REASONS[code]
    return {"code": code, "message": message, "action": action}


_VALIDATION_TO_CODE = {"TOO_CLOSE": "TOO_CLOSE", "TOO_FAR": "TOO_FAR", "PARTIALLY_VISIBLE": "PARTLY_VISIBLE",
                       "INSUFFICIENT_FRAMING": "PARTLY_VISIBLE", "OBSTRUCTED": "OBSTRUCTED"}


def validation_reason_code(chicken) -> str:
    """Farmer-facing reason for a non-READY chicken. A bird that is merely small or large in the frame is a distance
    problem (TOO_FAR / TOO_CLOSE), not 'partly hidden': the stored framing message tells them apart."""
    from utils.user_messages import SCAN_MESSAGES
    status = getattr(chicken, "validation_status", None)
    if status == "INSUFFICIENT_FRAMING":
        message = getattr(chicken, "validation_message", None)
        if message == SCAN_MESSAGES["TOO_FAR"][:255]:
            return "TOO_FAR"
        if message == SCAN_MESSAGES["TOO_CLOSE"][:255]:
            return "TOO_CLOSE"
    return _VALIDATION_TO_CODE.get(status, "DETECTION_NOT_READY")


def weight_status(chicken, effective_weight, note: str | None = None, hints: list[str] | None = None) -> dict:
    """``note`` = a specific capture-problem code found while preparing the estimate (see weight_evidence.assess);
    ``hints`` = optional tips that never block a result. Missing optional components are never a reason."""
    extra = {"hints": [dict(zip(("message", "action"), WEIGHT_HINTS[h]), code=h) for h in (hints or []) if h in WEIGHT_HINTS]}
    extra = extra if extra["hints"] else {}
    if effective_weight is not None:
        return {"available": True, "reasons": [], **extra}
    codes = []
    if note in _REASONS:
        codes.append(note)
    elif getattr(chicken, "weight_eligibility", None) == "INELIGIBLE":
        codes.append(validation_reason_code(chicken))
    else:
        model = load_model()
        if model is None:
            codes.append("MODEL_NOT_TRAINED")
        if getattr(chicken, "scale_px_per_cm", None) is None:
            codes.append("CALIBRATION_REQUIRED")
        if model is not None and not codes:
            codes.append("OUTSIDE_TRAINED_RANGE")
    return {"available": False, "reasons": [_reason(c) for c in codes], **extra}


def oil_status(effective_weight, oil_estimate: dict) -> dict:
    if oil_estimate.get("estimated_oil_g") is not None or oil_estimate.get("estimated_oil_ml") is not None:
        return {"available": True, "reasons": []}
    code = oil_estimate.get("reason")
    return {"available": False, "reasons": [_reason(code if code in _REASONS else "WEIGHT_UNAVAILABLE")]}


def model_diagnostics() -> dict:
    """What is configured on THIS server (no secrets, no values)."""
    import os
    from scan_cv import detector
    from scan_cv.weight_model import MODEL_FILE
    oil_file = os.path.join(os.path.dirname(MODEL_FILE), "oil_model.json")
    weight = load_model()
    from scan_cv.weight_model import last_problems
    from services import oil_estimator
    rejected = last_problems()
    oil = oil_estimator.load_model()
    from services import fat_oil_engine
    research = fat_oil_engine.load_models()
    return {
        "fat_oil_research_models": {"enabled": fat_oil_engine.enabled(),
                                    "fat_version": (research["fat"] or {}).get("version"),
                                    "oil_version": (research["oil"] or {}).get("version"),
                                    "status": "experimental", "problems": research["problems"]},
        "weight_model": {"configured": weight is not None, "version": (weight or {}).get("version"),
                         "failure_code": None if weight else ("WEIGHT_MODEL_INVALID" if rejected
                                                              else "WEIGHT_MODEL_NOT_CONFIGURED"),
                         "problems": rejected,
                         "metrics": (weight or {}).get("metrics"),
                         "needs": None if weight else "models/weight_model.json fitted from real scale-weighed "
                                  "birds with calibration markers (scripts/fit_weight_model.py)."},
        "oil_model": {"configured": oil is not None, "version": (oil or {}).get("version"),
                      "file_present": os.path.exists(oil_file),
                      "problems": oil_estimator.last_problems()},
        "detector_file_present": os.path.exists(detector.MODEL_PATH),
        "detector": detector.model_info(with_hash=True),
    }
