"""
Pydantic schemas for the chicken detection endpoint's request/response bodies.
"""

from pydantic import BaseModel
from typing import List, Optional, Any


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


class ChickenDetection(BaseModel):
    angle: Optional[str] = None
    tracking_id: int
    confidence: Optional[float] = None   # None for a chicken confirmed by the vision check with no box
    bounding_box: BoundingBox
    validation_status: Optional[str] = None
    valid: Optional[bool] = None
    message: Optional[str] = None
    weight_eligibility: Optional[str] = None
    visibility: Optional[dict[str, Any]] = None
    detection_source: Optional[str] = None  # internal provenance (primary_yolo, weak_candidate_recovery, targeted_yolo_recovery, ...)
    weak_verified: Optional[bool] = None     # recovered below the detector threshold by the on-device chicken check
    box_norm: Optional[BoundingBox] = None   # top-left fractions (0-1) of the analysed image
    # Compact mask summary (pixels/ratios, no mask pixels). Boxes stay what the app draws.
    mask: Optional[Any] = None


class DetectionResponse(BaseModel):
    angle: Optional[str] = None
    scan_photo_id: Optional[int] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    box_format: Optional[str] = None
    success: bool
    total_chickens: int
    detections: List[ChickenDetection]
    raw_response: Optional[Any] = None
    validation: Optional[Any] = None
    # How the count was reached: original detector count, recovered count, verified count, and any user confirmation.
    count_audit: Optional[Any] = None
    group_limit: Optional[Any] = None
    notice: Optional[str] = None   # non-blocking, e.g. "Some chickens may have been missed. Try another scan."
