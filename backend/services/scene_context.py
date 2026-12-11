"""Scene context and scale-reading interpretation (deterministic; no provider calls).

The vision model only DESCRIBES the scene (posture, scale, people, background) and transcribes a
display if one is legible. This module decides what that means:
- sitting/resting is normal and never evidence of illness;
- a scale reading is only ever a SUGGESTION that the user must confirm before it becomes a
  user-measured weight. It is never used for regression, health or readiness on its own.
"""
from __future__ import annotations

from schemas.analysis_schema import ScaleReading, SceneContext

MIN_PLAUSIBLE_KG = 0.05
MAX_PLAUSIBLE_KG = 15.0
_TO_KG = {"kg": 1.0, "g": 0.001, "lb": 0.45359237, "oz": 0.0283495231}
RELAXED_POSTURES = {"sitting", "resting", "crouching"}

SCALE_NOTE = "Read from the image by AI. Check it against the scale display; it is used only if you confirm it."


def interpret_scale_reading(reading: ScaleReading | None) -> dict:
    """Returns a report block. status: NOT_PRESENT | NOT_LEGIBLE | IMPLAUSIBLE | SUGGESTED."""
    base = {"requires_confirmation": True, "source": "ai_scale_reading", "applied": False}
    if reading is None or not reading.visible:
        return {**base, "status": "NOT_PRESENT", "requires_confirmation": False}
    if reading.display_type == "analog":
        # A vision model cannot reliably read a needle position; a guess must never look like a measurement.
        return {**base, "status": "ANALOG_DETECTED",
                "note": "An analog weighing scale was detected. Please enter its reading."}
    if reading.display_type != "digital" or not reading.legible or reading.value is None or reading.unit is None:
        return {**base, "status": "NOT_LEGIBLE",
                "note": "A scale is visible but its display could not be read reliably. Enter the weight yourself."}
    kg = round(reading.value * _TO_KG[reading.unit], 3)
    if not (MIN_PLAUSIBLE_KG <= kg <= MAX_PLAUSIBLE_KG):
        return {**base, "status": "IMPLAUSIBLE", "raw_value": reading.value, "unit": reading.unit,
                "note": "The value read is outside a plausible chicken weight, so it was not suggested."}
    return {**base, "status": "SUGGESTED", "raw_value": reading.value, "unit": reading.unit,
            "suggested_weight_kg": kg, "note": SCALE_NOTE}


def scene_report(scene: SceneContext | None, hidden_regions: set[str]) -> dict:
    scene = scene or SceneContext()
    notes = []
    if scene.posture in RELAXED_POSTURES:
        notes.append("The bird is sitting or resting, which is normal. Posture and movement were not "
                     "used as signs of illness.")
    if scene.on_scale or scene.scale_visible:
        notes.append("A weighing scale is in view.")
    if scene.people_visible:
        notes.append("A person is in view; only the chicken was assessed.")
    if scene.partly_obstructed or hidden_regions:
        notes.append("Parts of the body are hidden, so those regions were not assessed.")
    return {"posture": scene.posture, "on_scale": scene.on_scale, "scale_visible": scene.scale_visible,
            "people_visible": scene.people_visible, "complex_background": scene.complex_background,
            "partly_obstructed": scene.partly_obstructed, "notes": notes}
