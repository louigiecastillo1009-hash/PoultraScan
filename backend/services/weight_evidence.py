"""Evidence rules around the (experimental) feature-assisted AI weight estimate.

Priority is unchanged and lives in AIPredictionService._effective_values: scale/user weight > approved regression >
experimental AI estimate. This module decides (a) how the AI estimate is DESIGNATED, (b) whether the evidence is
sufficient to show it at all, and (c) runs the conditional secondary-vision evidence check. It never creates a number
and never averages models.
"""
from __future__ import annotations

import json
import os

from ai import dual_vision

MAX_DUAL_PER_SCAN = 2


def mask_data(chicken) -> dict:
    try:
        return json.loads(chicken.mask_features) if getattr(chicken, "mask_features", None) else {}
    except (TypeError, ValueError):
        return {}


def depth_note(seg: dict | None) -> str | None:
    """Plain-language relative-depth fact for the vision prompt. Never presented as a distance or thickness."""
    depth = (seg or {}).get("depth") or {}
    if not depth.get("available"):
        return None
    return (f"relative depth (not centimetres, not thickness): the bird stands out from its surroundings by "
            f"{depth['foreground_background_separation']:.2f} and its surface varies by {depth['relative_depth_spread']:.2f} "
            f"on a 0-1 scale for this photo")


def weight_basis(chicken) -> str:
    """How the AI weight estimate was supported: reliable software outline = feature_assisted, else image_only."""
    return "feature_assisted" if mask_data(chicken).get("reliable") else "image_only"


_BLUR = ("blur", "motion", "focus", "shak")
_LIGHT = ("dark", "light", "bright", "glare", "exposure", "shadow", "dim")
_VALIDATION = {"TOO_CLOSE": "TOO_CLOSE", "TOO_FAR": "TOO_FAR", "PARTIALLY_VISIBLE": "PARTLY_VISIBLE",
               "INSUFFICIENT_FRAMING": "PARTLY_VISIBLE", "OBSTRUCTED": "OBSTRUCTED"}


def _quality_reason(quality: dict) -> str:
    text = " ".join([*(quality.get("issues") or []), quality.get("note") or ""]).lower()
    if any(w in text for w in _BLUR):
        return "BLURRY"
    if any(w in text for w in _LIGHT):
        return "POOR_LIGHTING"
    return "IMAGE_UNUSABLE"


def small_frame_allowed(chicken) -> bool:
    """OPT-IN (SCAN_VISUAL_WEIGHT_MIN_CROP_PX, unset = off). The visual estimate does not use geometry, so a bird that is only
    SMALL IN THE FRAME (the frame-share rule, TOO_FAR) may still be estimated when its own crop is large enough. Cut-off, obstructed
    and too-close birds are never allowed. UNVALIDATED: no physical-weight evidence exists for this relaxation."""
    try:
        minimum = float(os.getenv("SCAN_VISUAL_WEIGHT_MIN_CROP_PX", "") or 0)
    except ValueError:
        return False
    if minimum <= 0 or getattr(chicken, "validation_status", None) != "INSUFFICIENT_FRAMING":
        return False
    from services.measurement_status import validation_reason_code
    if validation_reason_code(chicken) != "TOO_FAR":
        return False
    w, h = getattr(chicken, "bounding_box_width", None), getattr(chicken, "bounding_box_height", None)
    return bool(w and h and min(float(w), float(h)) >= minimum)


def assess(chicken, screening: dict | None = None) -> dict:
    """Can an AI weight estimate be shown? Only a SIGNIFICANT, RECOVERABLE capture problem withholds it, with the
    specific reason: unusable image (blur / lighting), wrong distance, part of the bird out of view or blocked.

    Deliberately NOT reasons: no marker, depth or landmark failure, an unreliable outline (the estimate is then
    labelled image_only), the second vision model being unavailable or disagreeing. The remaining evidence decides.
    """
    basis = weight_basis(chicken)
    code = _VALIDATION.get(getattr(chicken, "validation_status", None))
    if code and small_frame_allowed(chicken):
        code = None
    if code:
        from services.measurement_status import validation_reason_code
        code = validation_reason_code(chicken)
        return {"sufficient": False, "reason": code, "basis": basis}
    quality = (screening or {}).get("image_quality") or {}
    if quality.get("usable") is False:
        return {"sufficient": False, "reason": _quality_reason(quality), "basis": basis}
    return {"sufficient": True, "reason": None, "basis": basis}


def hints(screening: dict | None) -> list[str]:
    """Optional tips that never block a result."""
    scale = (screening or {}).get("scale_reading") or {}
    return ["SCALE_UNREADABLE"] if scale.get("status") in ("NOT_LEGIBLE", "AMBIGUOUS") else []


def _wanted(screening: dict, observation) -> bool:
    """Conditional mode: only photos where the secondary check can change something."""
    if os.getenv("DUAL_VISION_MODE", "conditional").strip().lower() == "always":
        return True
    scale = (screening.get("scale_reading") or {}).get("status")
    return bool(screening.get("visual_weight_kg") or scale not in (None, "NOT_PRESENT"))


def run_dual_vision(screenings, observations, crops, scan_id=None, orchestrator=None) -> dict:
    """Attach screening["dual_vision"] for the few chickens worth a second look. Never raises."""
    usage = {"requests": 0, "status": "disabled"}
    try:
        from ai.orchestrator import ScanBudget, get_orchestrator
        orch = orchestrator or get_orchestrator()
        if not dual_vision.enabled(orch):
            return usage
        budget = ScanBudget(orch.settings, scan_id)
        usage["status"] = "ran"
        done = 0
        for screening, obs, crop in zip(screenings, observations, crops):
            if done >= MAX_DUAL_PER_SCAN or crop is None or not _wanted(screening, obs):
                continue
            done += 1
            second = dual_vision.run_secondary(orch, budget, crop)
            usage["requests"] += 1 if second["status"] == "OK" else 0
            primary = dual_vision.primary_from_observation(obs)
            if second["status"] != "OK":
                screening["dual_vision"] = {"status": "SECONDARY_UNAVAILABLE", "dual_verified": False,
                                            "reason": second["reason"]}
                continue
            cmp = dual_vision.compare(primary, second["evidence"], fields=dual_vision.PRIMARY_FIELDS)
            screening["dual_vision"] = {**cmp, "provider": second.get("provider"), "model": second.get("model")}
            if any(c.startswith("scale_value") for c in cmp.get("contradictions", [])):
                # The independent second read disagrees about the digits: the reading is no longer reliable, so it is
                # not selected automatically (services.weight_selection) and the farmer is asked for a clearer photo.
                (screening.get("scale_reading") or {}).update(
                    dual_vision_conflict=True, applied=False, requires_confirmation=True,
                    note="The scale display could not be confirmed. Retake the photo with the display clearly in view.")
    except Exception as exc:  # noqa: BLE001 - verification is optional and must never break a scan
        usage = {**usage, "status": "error", "error": type(exc).__name__}
    return usage
