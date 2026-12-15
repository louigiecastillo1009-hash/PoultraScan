"""Structured per-chicken assessment trace: WHY a weight, fat or oil value is (not) available, as internal reason codes.

Diagnostic only. It never produces a number and is not shown to farmers as-is (farmer wording lives in
services/measurement_status.py). It carries no image data and no credentials, so it is safe to log and to store with
the scan response.
"""
from __future__ import annotations

import json
import logging

logger = logging.getLogger(__name__)

_FRAMING = {"TOO_CLOSE": "TOO_CLOSE", "TOO_FAR": "TOO_FAR", "PARTLY_VISIBLE": "INSUFFICIENT_VISIBILITY",
            "OBSTRUCTED": "INSUFFICIENT_VISIBILITY", "DETECTION_NOT_READY": "INSUFFICIENT_VISIBILITY",
            "BLURRY": "IMAGE_UNUSABLE", "POOR_LIGHTING": "IMAGE_UNUSABLE", "IMAGE_UNUSABLE": "IMAGE_UNUSABLE",
            "MODEL_NOT_TRAINED": "REGRESSION_NOT_ELIGIBLE", "CALIBRATION_REQUIRED": "METRIC_SCALE_UNAVAILABLE",
            "OUTSIDE_TRAINED_RANGE": "REGRESSION_NOT_ELIGIBLE"}
_OIL = {"WEIGHT_UNAVAILABLE": "WEIGHT_ESTIMATE_UNAVAILABLE", "OIL_OUT_OF_RANGE": "FAT_OIL_OUT_OF_SUPPORTED_RANGE",
        "OIL_OUT_OF_EXPERIMENTAL_RANGE": "FAT_OIL_OUT_OF_SUPPORTED_RANGE", "OIL_MODEL_UNAVAILABLE": "FAT_OIL_MODEL_UNAVAILABLE",
        "OIL_INCONSISTENT": "FAT_OIL_INCONSISTENT"}


def build(chicken, effective_weight, weight_status: dict, oil_status: dict, oil_estimate: dict, screening: dict | None,
          eligibility: dict | None = None) -> dict:
    """Reason codes for one verified chicken. A chicken reaching this point is a verified chicken (object identity is
    decided earlier and is independent of every code below)."""
    codes: list[str] = []
    if effective_weight is None:
        for reason in weight_status.get("reasons", []):
            codes.append(_FRAMING.get(reason["code"], reason["code"]))
        if (screening or {}).get("provider_unavailable"):
            codes.append("VISION_PROVIDER_UNAVAILABLE")
        visual_reason = ((eligibility or {}).get("visual_weight") or {}).get("reason")
        if visual_reason in ("VISION_NO_WEIGHT_RETURNED", "VISION_RESPONSE_INVALID", "VISION_PROVIDER_UNAVAILABLE"):
            codes.append(visual_reason)
        codes.append("WEIGHT_ESTIMATE_UNAVAILABLE")
    fat_ok = oil_estimate.get("estimated_fat_g") is not None
    oil_ok = oil_estimate.get("estimated_oil_g") is not None
    if effective_weight is not None and not (fat_ok and oil_ok):
        for reason in oil_status.get("reasons", []):
            codes.append(_OIL.get(reason["code"], reason["code"]))
        codes.append("FAT_REGRESSION_NOT_ELIGIBLE" if not fat_ok else "OIL_REGRESSION_NOT_ELIGIBLE")
    trace = {"validation_status": getattr(chicken, "validation_status", None),
             "weight_available": effective_weight is not None, "fat_available": fat_ok, "oil_available": oil_ok,
             "weight_source": oil_estimate.get("weight_source"),
             "reason_codes": list(dict.fromkeys(codes)), "eligibility": eligibility}
    log(getattr(chicken, "scan_session_id", None), getattr(chicken, "id", None), trace)
    return trace


def log(scan_id, chicken_id, trace: dict) -> None:
    """One structured line per chicken (no images, no credentials)."""
    logger.info("assessment_trace %s", json.dumps({"scan": scan_id, "chicken": chicken_id, **trace}, default=str))
