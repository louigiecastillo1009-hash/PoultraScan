from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import datetime
from typing import Any, Optional, List
from enum import Enum


class ImageTypeSchema(str, Enum):
    WEBCAM = "WEBCAM"
    FRONT = "FRONT"
    BACK = "BACK"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    SIDE = "SIDE"     # Enhanced Scan photo 1
    TOP = "TOP"       # Enhanced Scan photo 2


class ChickenPredictionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    detected_chicken_id: int
    tracking_id: Optional[int] = None
    measured_weight_kg: Optional[float] = None
    measured_height_cm: Optional[float] = None
    assessment_status: str = "ASSESSED"
    chicken_image_id: int
    image_url: str
    ai_prediction_id: int
    disease: str
    # Detector/vision confidences are no longer fabricated; None for screening results.
    confidence: Optional[float] = None
    healthy: Optional[bool]
    # False when the photo framing (camera too close/too far) makes an
    # honest size/health assessment impossible — the card then shows the
    # reposition-camera message from cannot_assess_reason.
    assessable: bool = True
    cannot_assess_reason: Optional[str] = None
    # Which source photo/angle this chicken came from (multi-angle scans).
    angle: Optional[str] = None
    reasoning: Optional[str] = None
    estimated_weight: Optional[float]
    # The vision model's confidence in its own weight ESTIMATE (0-100).
    weight_confidence: Optional[float] = None
    estimated_oil_ml: Optional[float]
    # User-entered corrections. When present they replace the AI values in
    # the UI and in totals; the original AI estimate is still returned.
    measured_weight_kg: Optional[float] = None
    measured_oil_ml: Optional[float] = None
    effective_weight: Optional[float] = None
    effective_oil_ml: Optional[float] = None
    weight_source: Optional[str] = None
    oil_source: Optional[str] = None
    # Provenance of the weight value (user_measured > calibrated_regression > legacy_visual).
    weight_method: Optional[str] = None
    # Why this weight was chosen: source, approval status, model version, camera angle, calibration status, quality tier,
    # fallback reason and the sources skipped (never a substituted default).
    weight_provenance: Optional[dict[str, Any]] = None
    weight_verified: bool = False
    # Present only when the recognised scale reading is the selected weight (how strongly it was checked).
    scale_evidence: Optional[dict[str, Any]] = None
    # For the experimental AI estimate: "feature_assisted" (reliable software outline) or "image_only".
    weight_basis: Optional[str] = None
    weight_caveat: Optional[str] = None
    weight_status: Optional[dict[str, Any]] = None
    oil_status: Optional[dict[str, Any]] = None
    predicted_weight_kg: Optional[float] = None
    ai_visual_weight_kg: Optional[float] = None
    weight_prediction_error: Optional[dict[str, Any]] = None
    weight_experimental: bool = False
    # Per-detection validation (CV pipeline); None for legacy scans.
    validation_status: Optional[str] = None
    validation_message: Optional[str] = None
    weight_eligibility: Optional[str] = None
    scan_mode: Optional[str] = None
    scale_px_per_cm: Optional[float] = None
    body_length_cm: Optional[float] = None
    body_width_cm: Optional[float] = None
    weight_model_version: Optional[str] = None
    # Rule-based health screening + oil provenance.
    screening_status: Optional[str] = None
    screening_label: Optional[str] = None
    health_screening: Optional[dict[str, Any]] = None
    knowledge_version: Optional[str] = None
    oil: Optional[dict[str, Any]] = None
    estimated_oil_g: Optional[float] = None
    oil_method: Optional[str] = None
    # Experimental research-regression collected-fat estimate (g) + its provenance (model versions, density, weight source).
    estimated_fat_g: Optional[float] = None
    fat_oil: Optional[dict[str, Any]] = None
    # Declared so the browser actually receives them (an undeclared field is silently dropped from the response):
    visibility: Optional[dict[str, Any]] = None        # edge-contact / visibility level of this chicken
    detection_basis: Optional[str] = None              # "weak_detector_verified" = recovered below the detector threshold
    weight_trace: Optional[dict[str, Any]] = None      # where this chicken's weight came from (provenance, no defaults)
    market_status: Optional[str] = None
    market_target_kg: Optional[float] = None
    market_ready_label: Optional[str] = None
    market_ready_note: Optional[str] = None
    market_ready: bool
    care_tips: str
    breed: Optional[str] = None
    recommendation: Optional[str] = None
    prevention_tips: Optional[str] = None
    severity: Optional[str] = None
    model_name: str
    model_version: str
    processing_time_ms: int
    created_at: datetime


class BatchPredictionResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    chickens: List[ChickenPredictionSchema]
    total_chickens: int
    total_weight: float
    total_oil_ml: float
    market_ready_count: int
    # True when every free AI provider (Gemini + OpenRouter fallbacks) was
    # rate-limited/quota-exhausted, so part of this scan could not be
    # analyzed and the frontend should show the "try again later" modal.
    quota_exhausted: bool = False
    quota_message: Optional[str] = None
    # Detected vs analyzed: aggregates cover analyzed chickens only.
    total_detected: Optional[int] = None
    analyzed_count: Optional[int] = None
    needs_rescan_count: Optional[int] = None
    weighed_count: Optional[int] = None
    average_weight: Optional[float] = None
    aggregate_scope: Optional[str] = None
    verified_count: Optional[int] = None
    skipped_chickens: List[dict[str, Any]] = []
    screening_counts: dict[str, int] = {}
    token_usage: Optional[dict[str, Any]] = None


class MeasurementSchema(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)
    measured_weight_kg: Optional[float] = Field(default=None, ge=0.001, le=99999, allow_inf_nan=False)
    measured_height_cm: Optional[float] = Field(default=None, ge=0.01, le=99999, allow_inf_nan=False)
    measured_oil_ml: Optional[float] = Field(default=None, ge=0.001, le=999999, allow_inf_nan=False)
    # Experimental oil measurements (grams). Yield % is computed, never submitted.
    measured_fat_weight_g: Optional[float] = Field(default=None, gt=0, le=99999, allow_inf_nan=False)
    measured_oil_weight_g: Optional[float] = Field(default=None, ge=0, le=99999, allow_inf_nan=False)
    # Optional research context for building the regression dataset.
    camera_distance_cm: Optional[float] = Field(default=None, ge=10, le=5000, allow_inf_nan=False)
    bird_tag: Optional[str] = Field(default=None, max_length=64)   # same physical bird across photos
    breed: Optional[str] = Field(default=None, max_length=64)
    age_days: Optional[int] = Field(default=None, ge=0, le=3650)
    research_notes: Optional[str] = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def _oil_not_above_fat(self):
        fat, oil = self.measured_fat_weight_g, self.measured_oil_weight_g
        if fat is not None and oil is not None and oil > fat:
            raise ValueError("Extracted oil weight cannot exceed the initial fat weight")
        return self


class MeasurementResponseSchema(MeasurementSchema):
    oil_yield_percent: Optional[float] = None
    # Re-derived with the new weight, so the card never keeps a stale oil method or fat estimate after an edit.
    oil_method: Optional[str] = None
    estimated_oil_g: Optional[float] = None
    estimated_fat_g: Optional[float] = None
    fat_oil: Optional[dict[str, Any]] = None
    weight_status: Optional[dict[str, Any]] = None
    oil_status: Optional[dict[str, Any]] = None
    predicted_weight_kg: Optional[float] = None
    ai_visual_weight_kg: Optional[float] = None
    weight_prediction_error: Optional[dict[str, Any]] = None
    detected_chicken_id: int
    effective_weight: Optional[float] = None
    effective_oil_ml: Optional[float] = None
    weight_source: Optional[str] = None
    oil_source: Optional[str] = None
    market_target_kg: Optional[float] = None
    market_ready: bool = False
    market_ready_label: Optional[str] = None
    market_ready_note: Optional[str] = None
