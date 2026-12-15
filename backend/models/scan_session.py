from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.sql import func
from database.base import Base
import enum


class ScanType(enum.Enum):
    WEBCAM = "WEBCAM"
    UPLOAD = "UPLOAD"


class ScanStatus(enum.Enum):
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ScanSession(Base):
    __tablename__ = "scan_sessions"

    id = Column(Integer, primary_key=True, index=True)

    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)

    scan_type = Column(Enum(ScanType), nullable=False)

    status = Column(
        Enum(ScanStatus),
        default=ScanStatus.PROCESSING,
        nullable=False
    )

    started_at = Column(DateTime(timezone=True), server_default=func.now())

    finished_at = Column(DateTime(timezone=True), nullable=True)

    # Several scans of one scanning session share a batch_id. They are observations, never a unique-bird count.
    batch_id = Column(String(40), nullable=True, index=True)
    # Retried "start scan" requests carry the same id, so one tap can never create two sessions.
    client_request_id = Column(String(64), nullable=True)
