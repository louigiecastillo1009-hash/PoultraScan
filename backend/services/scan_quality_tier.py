"""Task-specific scan quality tiers: GOOD / LIMITED / INSUFFICIENT (pure function; no I/O, no AI).

A tier answers "is the evidence adequate for THIS task?", never "is the photo pretty?":

  GOOD          an eligible prediction method's requirements are met -> proceed normally
  LIMITED       something optional is missing (calibration, known angle, depth, second AI check) but a supported
                method remains -> continue, with provenance saying what was missing
  INSUFFICIENT  evidence is inadequate for the requested task -> actionable guidance, NOT a number

Missing OPTIONAL inputs (marker, depth, secondary verification, landmarks) never lower a tier by themselves, and
weight problems never block the health task. Chicken-count validation is preserved (INSUFFICIENT for the weight
task when the single-chicken target is not resolved).

Thresholds are the pipeline's existing tested framing/quality limits (scan_cv.config.ScanParams) plus ONE measured
constant: MIN_LONG_SIDE_PX. Measured by downscaling real photos (docs/DISTANCE_ROBUSTNESS.md): shape descriptors were
unchanged (aspect/solidity within 1%) down to a chicken long side of ~146 px and drifted (+14% solidity) at ~104 px,
so 150 px is the smallest long side at which shape descriptors are trusted.
"""
from __future__ import annotations

GOOD, LIMITED, INSUFFICIENT = "good", "limited", "insufficient"
MIN_LONG_SIDE_PX = 150.0

# validation_status (scan_validation_service) -> (insufficient for weight?, guidance code)
_BLOCKING = {
    "INSUFFICIENT_FRAMING": "MOVE_CLOSER", "TOO_CLOSE": "STEP_BACK", "PARTIALLY_VISIBLE": "KEEP_WHOLE_CHICKEN_VISIBLE",
    "OBSTRUCTED": "KEEP_WHOLE_CHICKEN_VISIBLE", "BLURRY": "HOLD_STEADY", "LOW_LIGHT": "MORE_LIGHT",
    "LOW_CONFIDENCE": "KEEP_WHOLE_CHICKEN_VISIBLE", "NO_DETECTION": "KEEP_WHOLE_CHICKEN_VISIBLE",
    "MULTIPLE_CHICKENS": "ONE_CHICKEN_AT_A_TIME",
}
_OK_STATUS = (None, "READY", "AI_CONFIRMED")


def assess(signals: dict, task: str = "weight") -> dict:
    """signals (all optional, missing = unknown, never assumed good):
      validation_status, segmentation_reliable, long_side_px, sharpness, motion_blur, brightness_ok,
      occlusion (bool), camera_angle, calibration_available, perspective_ok, depth_available,
      verified_scale (bool), compatible_model (bool), angle_compatible_model (bool), single_target (bool)
    Returns {tier, task, reasons[], guidance[], missing_optional[], eligible_methods[]}."""
    reasons, guidance, missing = [], [], []

    def block(reason, code=None):
        reasons.append(reason)
        if code and code not in guidance:
            guidance.append(code)

    status = signals.get("validation_status")
    if task == "health":     # only an unusable photo / no chicken blocks health screening
        if status in ("NO_DETECTION",) or signals.get("single_target") is False or signals.get("usable") is False:
            block("no_assessable_chicken", "KEEP_WHOLE_CHICKEN_VISIBLE")
            return _result(INSUFFICIENT, task, reasons, guidance, missing, [])
        if signals.get("verified_scale") is None and signals.get("calibration_available") is False:
            missing.append("calibration")
        return _result(GOOD if not missing else LIMITED, task, reasons, guidance, missing, ["health_screening"])

    # ---- weight task ----
    if signals.get("verified_scale"):
        # a verified physical reading is the highest-priority source and needs no image geometry
        return _result(GOOD, task, ["verified_scale_reading"], guidance, missing, ["scale_reading"])
    if status not in _OK_STATUS:
        block(f"validation:{status}", _BLOCKING.get(status, "KEEP_WHOLE_CHICKEN_VISIBLE"))
    if signals.get("single_target") is False:
        block("single_target_not_resolved", "ONE_CHICKEN_AT_A_TIME")
    ls = signals.get("long_side_px")
    if ls is not None and ls < MIN_LONG_SIDE_PX:
        block("chicken_too_small_in_photo", "MOVE_CLOSER")
    if signals.get("motion_blur") or (signals.get("sharpness") is not None and signals["sharpness"] < 60.0):
        block("blurred", "HOLD_STEADY")
    if signals.get("brightness_ok") is False:
        block("lighting", "MORE_LIGHT")
    if signals.get("occlusion"):
        block("occluded", "KEEP_WHOLE_CHICKEN_VISIBLE")
    if reasons:
        return _result(INSUFFICIENT, task, reasons, guidance + ["WEIGHT_UNAVAILABLE"], missing, [])

    methods = []
    if signals.get("calibration_available"):
        methods.append("calibrated_regression")
    else:
        missing.append("calibration")
    if signals.get("angle_compatible_model"):
        methods.append("angle_compatible_model")
    if signals.get("camera_angle") in (None, "unknown"):
        missing.append("camera_angle")
    if signals.get("segmentation_reliable") is False:
        missing.append("reliable_outline")
    if signals.get("depth_available") is False:
        missing.append("depth")                         # optional: never lowers the tier alone
    methods.append("ai_visual_estimate")                # existing, clearly labelled experimental, always available
    strong = signals.get("calibration_available") or signals.get("angle_compatible_model")
    tier = GOOD if strong and signals.get("segmentation_reliable") is not False else LIMITED
    if tier == LIMITED and not strong:
        # Angle advice only when the angle is KNOWN: an overhead photo has no approved model, so suggest a side view.
        # (A handheld photo of unknown angle gets no angle advice: that would be noise on every scan.)
        if signals.get("camera_angle") == "top_view":
            guidance.append("TRY_SIDE_VIEW")
        elif signals.get("camera_angle") in ("side_view", "front_view", "rear_view", "oblique_view")                 and signals.get("overhead_model_available"):
            guidance.append("TRY_OVERHEAD")
    if signals.get("digital_zoom") and signals["digital_zoom"] > 1.0:
        guidance.append("AVOID_ZOOM")
    return _result(tier, task, reasons, guidance, missing, methods)


def _result(tier, task, reasons, guidance, missing, methods):
    return {"tier": tier, "task": task, "reasons": reasons, "guidance": list(dict.fromkeys(guidance)),
            "missing_optional": missing, "eligible_methods": methods}


def signals_from(chicken=None, screening: dict | None = None, *, calibration_available: bool | None = None,
                 verified_scale: bool | None = None) -> dict:
    """Signals from data already stored with a scan (no recomputation, no AI)."""
    scr = screening or {}
    info = scr.get("scan_info") or {}
    quality = scr.get("image_quality") or {}
    seg = info.get("segmentation")
    return {
        "validation_status": getattr(chicken, "validation_status", None),
        "segmentation_reliable": None if seg is None else seg == "reliable",
        "usable": quality.get("usable"),
        "motion_blur": True if quality.get("blurry") else None,
        "calibration_available": (getattr(chicken, "scale_px_per_cm", None) is not None
                                  if calibration_available is None else calibration_available),
        "verified_scale": verified_scale,
        "camera_angle": (scr.get("camera_view") or {}).get("camera_angle"),
        "angle_compatible_model": bool((scr.get("camera_view") or {}).get("compatible_model_ids")),
    }
