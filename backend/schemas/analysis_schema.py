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


class ChickenObservation(BaseModel):
    """One chicken image's output from the vision model (id = image_N)."""
    model_config = ConfigDict(extra="ignore")
    image_id: Optional[str] = None
    chicken_visible: bool = True
    image_quality: ImageQuality = Field(default_factory=ImageQuality)
    regions: dict[str, Visibility] = Field(default_factory=dict)
    observations: list[Observation] = Field(default_factory=list, max_length=40)

    @field_validator("regions", mode="before")
    @classmethod
    def _regions(cls, value):
        if not isinstance(value, dict):
            return {}
        return {str(k).strip().lower(): v for k, v in value.items()}
