"""Why a weight / oil value is (not) available, as structured, user-presentable reasons.

Derived from stored state, so it also works for scans saved before this existed. Technical detail
goes to logs; the messages here are what a farmer sees. Nothing here produces a number.
"""
from __future__ import annotations

from scan_cv.weight_model import load_model

SCALE_ACTION = "Weigh the bird on a scale and enter the weight (or confirm the scale reading if one was found)."

_REASONS = {
    "DETECTION_NOT_READY": ("This detection did not pass the framing and visibility checks.",
                            "Retake the photo with the whole bird clearly in view."),
    "MODEL_NOT_TRAINED": ("The weight estimation model has not been set up on this server yet, so weight "
                          "cannot be estimated from the photo.", SCALE_ACTION),
    "CALIBRATION_REQUIRED": ("No calibration marker was found in the photo, so the bird's size cannot be "
                             "converted to real units.",
                             "Place the printed marker beside the bird, on the same surface, and rescan."),
    "OUTSIDE_TRAINED_RANGE": ("The measured size is outside the range the weight model was trained on, so no "
                              "estimate is given.", SCALE_ACTION),
    "WEIGHT_UNAVAILABLE": ("The oil estimate needs a weight first.",
                           "Enter the scale weight to get an oil estimate."),
}


def _reason(code: str) -> dict:
    message, action = _REASONS[code]
    return {"code": code, "message": message, "action": action}


def weight_status(chicken, effective_weight) -> dict:
    if effective_weight is not None:
        return {"available": True, "reasons": []}
    codes = []
    if getattr(chicken, "weight_eligibility", None) == "INELIGIBLE":
        codes.append("DETECTION_NOT_READY")
    else:
        model = load_model()
        if model is None:
            codes.append("MODEL_NOT_TRAINED")
        if getattr(chicken, "scale_px_per_cm", None) is None:
            codes.append("CALIBRATION_REQUIRED")
        if model is not None and not codes:
            codes.append("OUTSIDE_TRAINED_RANGE")
    return {"available": False, "reasons": [_reason(c) for c in codes]}


def oil_status(effective_weight, oil_estimate: dict) -> dict:
    if oil_estimate.get("estimated_oil_g") is not None or oil_estimate.get("estimated_oil_ml") is not None:
        return {"available": True, "reasons": []}
    return {"available": False, "reasons": [_reason("WEIGHT_UNAVAILABLE")]}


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
    return {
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
    }
