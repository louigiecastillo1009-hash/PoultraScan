"""Structured contracts for the hybrid health-screening pipeline.

The vision model may only return ``ChickenObservation`` objects: visibility
and per-region observations drawn from a fixed symptom vocabulary. It has no
fields for diseases, probabilities, weights or oil, so it cannot supply them.
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Visibility(str, Enum):
    VISIBLE = "VISIBLE"
    PARTLY_VISIBLE = "PARTLY_VISIBLE"
    NOT_VISIBLE = "NOT_VISIBLE"


class ObservationStatus(str, Enum):
    OBSERVED = "OBSERVED"
    NOT_OBSERVED = "NOT_OBSERVED"
    NOT_VISIBLE = "NOT_VISIBLE"
    UNCERTAIN = "UNCERTAIN"


class ScreeningStatus(str, Enum):
    NO_VISIBLE_ABNORMALITIES = "NO_VISIBLE_ABNORMALITIES"
    POSSIBLE_VISIBLE_ABNORMALITIES = "POSSIBLE_VISIBLE_ABNORMALITIES"
    FURTHER_EXAMINATION_RECOMMENDED = "FURTHER_EXAMINATION_RECOMMENDED"
    URGENT_VET_ASSESSMENT = "URGENT_VET_ASSESSMENT"
    INSUFFICIENT_VISUAL_EVIDENCE = "INSUFFICIENT_VISUAL_EVIDENCE"
    RESCAN_REQUIRED = "RESCAN_REQUIRED"


STATUS_LABELS = {
    ScreeningStatus.NO_VISIBLE_ABNORMALITIES: "No visible abnormalities in assessed regions",
    ScreeningStatus.POSSIBLE_VISIBLE_ABNORMALITIES: "Possible visible abnormalities",
    ScreeningStatus.FURTHER_EXAMINATION_RECOMMENDED: "Further examination recommended",
    ScreeningStatus.URGENT_VET_ASSESSMENT: "Urgent veterinary assessment recommended",
    ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE: "Insufficient visual evidence",
    ScreeningStatus.RESCAN_REQUIRED: "Rescan required",
}


class ImageQuality(BaseModel):
    model_config = ConfigDict(extra="ignore")
    usable: bool = True
    blurry: bool = False
    issues: list[str] = Field(default_factory=list, max_length=6)
    note: str = Field("", max_length=240)


class Observation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    region: str = Field(max_length=24)
    symptom: str = Field(max_length=80)  # vocabulary id preferred; free text is normalised later
    status: ObservationStatus
    evidence: str = Field("", max_length=240)

    @field_validator("region")
    @classmethod
    def _region(cls, value: str) -> str:
        return value.strip().lower()


POSTURES = ("standing", "sitting", "resting", "crouching", "unknown")
SCALE_UNITS = ("kg", "g", "lb", "oz")
_UNIT_ALIASES = {"kgs": "kg", "kilogram": "kg", "kilograms": "kg", "grams": "g", "gram": "g",
                 "lbs": "lb", "pound": "lb", "pounds": "lb", "ounce": "oz", "ounces": "oz"}


class SceneContext(BaseModel):
    """What the photo shows besides the bird. Descriptive only; never evidence of illness."""
    model_config = ConfigDict(extra="ignore")
    posture: str = "unknown"
    on_scale: bool = False
    scale_visible: bool = False
    people_visible: bool = False
    complex_background: bool = False
    partly_obstructed: bool = False

    @field_validator("posture", mode="before")
    @classmethod
    def _posture(cls, value):
        value = str(value or "unknown").strip().lower()
        return value if value in POSTURES else "unknown"


class ScaleReading(BaseModel):
    """A transcription of a weighing-scale display, if one is legible. Never trusted on its own."""
    model_config = ConfigDict(extra="ignore")
    visible: bool = False
    legible: bool = False
    value: Optional[float] = None
    unit: Optional[str] = None
    display_type: str = "unknown"   # digital | analog | unknown

    @field_validator("display_type", mode="before")
    @classmethod
    def _display_type(cls, value):
        value = str(value).strip().lower() if value is not None else "unknown"
        return value if value in ("digital", "analog") else "unknown"

    @field_validator("unit", mode="before")
    @classmethod
    def _unit(cls, value):
        value = str(value).strip().lower() if value is not None else None
        value = _UNIT_ALIASES.get(value, value)
        return value if value in SCALE_UNITS else None

    @field_validator("value", mode="before")
    @classmethod
    def _value(cls, value):
        try:
            number = float(value)
        except (TypeError, ValueError):
            return None
        return number if 0 < number < float("inf") else None


class ChickenObservation(BaseModel):
    """One chicken image's output from the vision model (id = image_N)."""
    model_config = ConfigDict(extra="ignore")
    image_id: Optional[str] = None
    chicken_visible: bool = True
    image_quality: ImageQuality = Field(default_factory=ImageQuality)
    regions: dict[str, Visibility] = Field(default_factory=dict)
    scene: SceneContext = Field(default_factory=SceneContext)
    scale_reading: Optional[ScaleReading] = None
    # Rough visual weight guess (kg). Unvalidated: only ever a labelled fallback, never a measurement.
    visual_weight_kg: Optional[float] = None
    observations: list[Observation] = Field(default_factory=list, max_length=40)

    @field_validator("visual_weight_kg", mode="before")
    @classmethod
    def _visual_weight(cls, value):
        try:
            number = float(value)
        except (TypeError, ValueError):
            return None
        return round(number, 2) if 0.05 <= number <= 15.0 else None

    @field_validator("regions", mode="before")
    @classmethod
    def _regions(cls, value):
        if not isinstance(value, dict):
            return {}
        return {str(k).strip().lower(): v for k, v in value.items()}
