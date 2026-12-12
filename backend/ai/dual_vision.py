"""Independent secondary-vision EVIDENCE check (never a second weight guess).

The secondary model (dedicated OpenRouter key, provider ``openrouter_vision``) sees only the photo and a fixed
question set; it is never shown the primary model's answers (no anchoring). Python then compares structured
evidence. It produces NO weight, and agreement between models is not treated as proof of anything physical:
an objective scale reading or validated calibration always outranks either model's visual impression.
"""
from __future__ import annotations

import os
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

SECONDARY = "openrouter_vision"
Posture = Literal["standing", "sitting", "resting", "crouching", "unknown"]


class VisionEvidence(BaseModel):
    """What one vision model reports about a photo. Extra/unknown keys are ignored, never executed."""
    model_config = ConfigDict(extra="ignore")
    chicken_visible: bool
    whole_body_visible: bool = False
    posture: Posture = "unknown"
    scale_visible: bool = False
    scale_display: Literal["digital", "analog", "unknown"] = "unknown"
    scale_value: float | None = Field(default=None, ge=0)
    scale_unit: Literal["kg", "g", "lb", "oz"] | None = None
    marker_visible: bool = False
    camera_angle: Literal["side", "top", "front", "oblique", "unknown"] = "unknown"
    limitations: list[str] = Field(default_factory=list, max_length=8)


SYSTEM = ("You verify what is visible in one photo of poultry for a farm app. Report only what you can see. "
          "Do not estimate weight, size, health, or anything you cannot see. Reply with one JSON object only.")
USER = ('Return JSON with keys: chicken_visible (bool), whole_body_visible (bool), posture '
        '("standing"|"sitting"|"resting"|"crouching"|"unknown"), scale_visible (bool), scale_display '
        '("digital"|"analog"|"unknown"), scale_value (number or null: only a fully legible digital display), '
        'scale_unit ("kg"|"g"|"lb"|"oz"|null), marker_visible (bool: a printed square black-and-white marker), '
        'camera_angle ("side"|"top"|"front"|"oblique"|"unknown"), limitations (short strings).')

_KG = {"kg": 1.0, "g": 0.001, "lb": 0.45359237, "oz": 0.028349523125}


def parse_evidence(data) -> VisionEvidence:
    if not isinstance(data, dict):
        raise ValueError("evidence must be a JSON object")
    try:
        ev = VisionEvidence.model_validate(data)
    except ValidationError as exc:
        raise ValueError("evidence failed validation") from exc
    if (scale_kg(ev) or 0) > 200:                       # a poultry scale reading above 200 kg is not credible
        raise ValueError("implausible scale value")
    return ev


def scale_kg(ev: VisionEvidence) -> float | None:
    if ev.scale_value is None or ev.scale_unit is None:
        return None
    return round(ev.scale_value * _KG[ev.scale_unit], 4)


def enabled(orch) -> bool:
    flag = os.getenv("DUAL_VISION_ENABLED", "false").strip().lower() in ("1", "true", "yes", "on")
    return flag and orch.can_run("dual_vision", vision=True, only=SECONDARY)


def run_secondary(orch, budget, image: bytes) -> dict:
    """One bounded request on the dedicated key ONLY (``only=``); failure is reported, never papered over."""
    if not enabled(orch):
        return {"status": "SECONDARY_UNAVAILABLE", "reason": "disabled_or_not_configured", "evidence": None}
    res = orch.run_json("dual_vision", system=SYSTEM, user=USER, budget=budget, images=[image],
                        validate=parse_evidence, only=SECONDARY)
    if not res.ok:
        return {"status": "SECONDARY_UNAVAILABLE", "reason": res.reason or "failed", "evidence": None}
    return {"status": "OK", "reason": None, "evidence": res.value, "provider": res.provider, "model": res.model}


def primary_from_observation(obs) -> VisionEvidence | None:
    """Evidence from the primary (Gemini) ChickenObservation. Only fields that observation really reports are filled;
    pass the matching ``fields`` to compare() so unreported ones are never counted as disagreement."""
    if obs is None:
        return None
    d = obs.model_dump(mode="json") if hasattr(obs, "model_dump") else dict(obs)
    scene, scale = d.get("scene") or {}, d.get("scale_reading") or {}
    legible = bool(scale.get("legible")) and scale.get("display_type") == "digital"
    unit = scale.get("unit")
    try:
        return VisionEvidence(
            chicken_visible=bool(d.get("chicken_visible", True)), posture=scene.get("posture") if scene.get("posture") in
            ("standing", "sitting", "resting", "crouching") else "unknown",
            scale_visible=bool(scale.get("visible") or scene.get("scale_visible")),
            scale_display=scale.get("display_type") if scale.get("display_type") in ("digital", "analog") else "unknown",
            scale_value=scale.get("value") if legible else None, scale_unit=unit if legible and unit in _KG else None)
    except ValidationError:
        return None


PRIMARY_FIELDS = ("chicken_visible", "posture", "scale_visible", "scale_value")


def compare(primary: VisionEvidence | None, secondary: VisionEvidence | None, objective_scale_kg: float | None = None,
            scale_tolerance: float = 0.005, fields=None) -> dict:
    """Structured comparison. Never averages, never produces a weight, never lets a model override a measurement."""
    if secondary is None or primary is None:
        return {"status": "SINGLE_VISION", "dual_verified": False, "contradictions": [], "agreements": [],
                "authoritative_scale_kg": objective_scale_kg,
                "note": "secondary verification did not run" if secondary is None else "primary evidence missing"}
    contradictions, agreements = [], []

    def check(name, a, b, ignore=("unknown",)):
        if (fields is not None and name not in fields) or a in ignore or b in ignore:
            return
        (agreements if a == b else contradictions).append(name)

    check("chicken_visible", primary.chicken_visible, secondary.chicken_visible, ())
    check("whole_body_visible", primary.whole_body_visible, secondary.whole_body_visible, ())
    check("posture", primary.posture, secondary.posture)
    check("camera_angle", primary.camera_angle, secondary.camera_angle)
    check("scale_visible", primary.scale_visible, secondary.scale_visible, ())
    check("marker_visible", primary.marker_visible, secondary.marker_visible, ())
    a, b = scale_kg(primary), scale_kg(secondary)
    if fields is not None and "scale_value" not in fields:
        pass
    elif a is not None and b is not None:
        (agreements if abs(a - b) / max(a, b) <= scale_tolerance else contradictions).append("scale_value")
    elif (a is None) != (b is None):
        contradictions.append("scale_value_read_by_one_model_only")
    notes = []
    if objective_scale_kg is not None and any(c.startswith("scale_value") for c in contradictions):
        notes.append("a disagreement about the scale value does not change the objective scale reading")
    return {"status": "CONTRADICTION" if contradictions else "AGREE", "dual_verified": not contradictions,
            "contradictions": contradictions, "agreements": agreements,
            "authoritative_scale_kg": objective_scale_kg, "notes": notes,
            "interpretation": "agreement is consistent evidence, not proof of any physical measurement"}
