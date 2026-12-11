"""Scene context and scale-reading interpretation (deterministic; no provider calls).

The vision model only DESCRIBES the scene (posture, scale, people, background) and transcribes a
display if one is legible. This module decides what that means:
- sitting/resting is normal and never evidence of illness;
- a scale reading is only ever a SUGGESTION that the user must confirm before it becomes a
  user-measured weight. It is never used for regression, health or readiness on its own.
"""
from __future__ import annotations

import re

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


# ---------------------------------------------------------------------------------------------------
# Whole-photo scale display (utils/scale_reader.py): text in, decision out. No provider calls here.
# ---------------------------------------------------------------------------------------------------
_NUMBER = re.compile(r"^\d{1,6}(\.\d{1,4})?$")
PRICE_TOLERANCE = 0.0004         # the scale computes the total from the weight it shows; allow only display rounding
_UNITS = {"kg": "kg", "kgs": "kg", "kilogram": "kg", "kilograms": "kg", "g": "g", "gm": "g", "gram": "g",
          "grams": "g", "lb": "lb", "lbs": "lb", "oz": "oz"}


def _number(text):
    """Digits exactly as shown -> float, or None. A lone comma is read as a decimal point; anything
    that still is not a plain number (letters, '?', '_', two separators) is rejected, never repaired."""
    if text is None:
        return None
    cleaned = str(text).strip().replace(" ", "")
    if cleaned.count(",") == 1 and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")
    if not _NUMBER.match(cleaned):
        return None
    return float(cleaned)


def _capacity_value(text):
    match = re.search(r"\d+(?:[.,]\d+)?", str(text or ""))
    return _number(match.group(0)) if match else None


ANALOG_NOTE = ("Scale reading from the dial, approximate. Check where the needle points, "
               "then use it or enter the weight yourself.")


def _interpret_analog_dial(raw: dict, base: dict, chickens_in_photo: int) -> dict:
    """A dial needle is read by the vision model, so it is only ever an APPROXIMATE SUGGESTION that the
    user confirms. The deterministic checks reject the usual mistakes: no clear needle, no unit, a
    value that is just the dial's printed maximum, a value above it, or an implausible chicken weight."""
    unreadable = {**base, "status": "ANALOG_DETECTED", "display_type": "analog",
                  "note": "Couldn't read the scale clearly. Enter the weight."}
    value = _number(raw.get("needle_reading_text"))
    unit = _UNITS.get(str(raw.get("dial_unit") or raw.get("weight_unit") or "").strip().lower())
    if not raw.get("needle_clear") or value is None or unit is None or value <= 0:
        return unreadable
    dial_max = _number(raw.get("dial_max_text")) or _capacity_value(raw.get("capacity_text"))
    if dial_max is not None and (value > dial_max or abs(value - dial_max) < 1e-9):
        return unreadable        # beyond the dial, or simply the printed maximum mistaken for the reading
    kg = round(value * _TO_KG[unit], 3)
    if not (MIN_PLAUSIBLE_KG <= kg <= MAX_PLAUSIBLE_KG):
        return {**base, "status": "IMPLAUSIBLE", "display_type": "analog", "raw_text": raw.get("needle_reading_text"),
                "unit": unit, "note": "The value read is outside a plausible chicken weight, so it was not suggested."}
    if chickens_in_photo != 1:
        return {**base, "status": "MULTIPLE_CHICKENS", "display_type": "analog", "scale_weight_kg": kg,
                "note": "A scale reading was found, but more than one chicken is in the photo. "
                        "Enter each chicken's own weight."}
    return {**base, "status": "SUGGESTED", "display_type": "analog", "approximate": True,
            "raw_text": raw.get("needle_reading_text"), "raw_value": value, "unit": unit,
            "suggested_weight_kg": kg, "price_check": None, "note": ANALOG_NOTE}


def interpret_scale_display(raw: dict | None, chickens_in_photo: int = 1) -> dict:
    """Decide what a transcribed scale display means. Statuses:
    NOT_PRESENT | ANALOG_DETECTED | NOT_LEGIBLE | AMBIGUOUS | IMPLAUSIBLE | MULTIPLE_CHICKENS | SUGGESTED.
    SUGGESTED is only ever a suggestion: it is used when the user confirms it."""
    base = {"requires_confirmation": True, "source": "ai_scale_reading", "applied": False,
            "origin": "whole_photo"}
    if not raw or not raw.get("scale_visible"):
        return {**base, "status": "NOT_PRESENT", "requires_confirmation": False}
    if raw.get("display_type") == "analog":
        return _interpret_analog_dial(raw, base, chickens_in_photo)
    unreadable = {**base, "status": "NOT_LEGIBLE",
                  "note": "Unable to read scale. Enter the weight yourself."}
    value = _number(raw.get("weight_text"))
    unit = _UNITS.get(str(raw.get("weight_unit") or "").strip().lower())
    if value is None or unit is None or raw.get("display_type") != "digital":
        return unreadable

    # The field must really be the weight: not a price, not the scale's printed capacity.
    unit_price, total_price = _number(raw.get("unit_price_text")), _number(raw.get("total_price_text"))
    capacity = _capacity_value(raw.get("capacity_text"))
    ambiguous = {**base, "status": "AMBIGUOUS", "raw_text": raw.get("weight_text"), "unit": unit,
                 "note": "Unable to read scale reliably. Check the display and enter the weight yourself."}
    if any(other is not None and abs(value - other) < 1e-9 for other in (unit_price, total_price, capacity)):
        return ambiguous

    kg = round(value * _TO_KG[unit], 3)
    price_check = None
    if unit_price is not None and total_price is not None:
        expected = kg * unit_price                      # price per kg x weight in kg
        price_check = abs(expected - total_price) <= max(0.06, PRICE_TOLERANCE * total_price)
        if not price_check:
            return ambiguous                            # the three numbers do not agree: do not guess which is right
    if not (MIN_PLAUSIBLE_KG <= kg <= MAX_PLAUSIBLE_KG):
        return {**base, "status": "IMPLAUSIBLE", "raw_text": raw.get("weight_text"), "unit": unit,
                "note": "The value read is outside a plausible chicken weight, so it was not suggested."}
    if chickens_in_photo != 1:
        return {**base, "status": "MULTIPLE_CHICKENS", "raw_text": raw.get("weight_text"), "unit": unit,
                "scale_weight_kg": kg,
                "note": "A scale reading was found, but more than one chicken is in the photo. "
                        "Enter each chicken's own weight."}
    return {**base, "status": "SUGGESTED", "raw_text": raw.get("weight_text"), "raw_value": value, "unit": unit,
            "suggested_weight_kg": kg, "price_check": price_check, "note": SCALE_NOTE}
