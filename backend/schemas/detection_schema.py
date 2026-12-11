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
    confidence: float
    bounding_box: BoundingBox
    validation_status: Optional[str] = None
    valid: Optional[bool] = None
    message: Optional[str] = None
    weight_eligibility: Optional[str] = None
    box_norm: Optional[BoundingBox] = None   # top-left fractions (0-1) of the analysed image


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
