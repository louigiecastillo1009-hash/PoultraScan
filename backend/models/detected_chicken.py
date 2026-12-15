from sqlalchemy import Boolean, Column, Integer, Float, DECIMAL, DateTime, ForeignKey, String, Text, false
from sqlalchemy.sql import func
from database.base import Base


class DetectedChicken(Base):
    __tablename__ = "detected_chickens"

    id = Column(Integer, primary_key=True, index=True)

    scan_session_id = Column(
        Integer,
        ForeignKey("scan_sessions.id"),
        nullable=False
    )

    # Which source photo (and its angle) this detection came from. Nullable
    # so pre-existing detections (created before multi-angle scans) keep
    # working — those are treated as belonging to the single uploaded photo.
    scan_photo_id = Column(
        Integer,
        ForeignKey("scan_photos.id", ondelete="SET NULL"),
        nullable=True
    )

    tracking_id = Column(Integer)
    # User-entered physical measurements; never inferred from image pixels.
    # These override the AI display values (and scan totals) while the
    # original AI estimate stays stored in AIPrediction.
    measured_weight_kg = Column(DECIMAL(8,3))
    measured_height_cm = Column(DECIMAL(8,2))
    measured_oil_ml = Column(DECIMAL(8,2))

    confidence = Column(DECIMAL(5,2))

    bounding_box_x = Column(Float)

    bounding_box_y = Column(Float)

    bounding_box_width = Column(Float)

    bounding_box_height = Column(Float)

    # Computer-vision validation + calibrated measurement (all nullable;
    # NULL status = legacy / unvalidated record).
    validation_status = Column(String(32))
    validation_message = Column(String(255))
    weight_eligibility = Column(String(32))
    scan_mode = Column(String(16))
    scale_px_per_cm = Column(Float)
    body_length_cm = Column(Float)
    body_width_cm = Column(Float)
    calibrated_weight_kg = Column(DECIMAL(6, 3))
    # Experimental oil measurements entered by the user (grams). Yield % is
    # always calculated from these, never stored or inferred.
    measured_fat_weight_g = Column(DECIMAL(10, 3))
    measured_oil_weight_g = Column(DECIMAL(10, 3))
    camera_distance_cm = Column(Float)
    bird_tag = Column(String(64))
    breed = Column(String(64))
    age_days = Column(Integer)
    research_notes = Column(String(500))
    weight_method = Column(String(32))
    weight_model_version = Column(String(50))
    # JSON: pixel/ratio features of the instance mask (scan_cv.segmentation). No pixel mask is stored.
    mask_features = Column(Text)
    # A detection the farmer removed: kept for audit and research, excluded from results, totals and analysis.
    user_removed = Column(Boolean, nullable=False, default=False, server_default=false())

    created_at = Column(DateTime(timezone=True), server_default=func.now())
