import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from datetime import datetime, timezone

from models.scan_session import ScanSession, ScanStatus
from models.farm import Farm
from schemas.scan_session_schema import CreateScanSessionSchema, UpdateScanSessionStatusSchema
from schemas.notification_schema import CreateNotificationSchema
from services.notification_service import NotificationService
from services.scan_photo_service import ScanPhotoService
from utils import photo_storage
from utils.ownership import require_owned_farm, require_owned_session

logger = logging.getLogger(__name__)


class ScanSessionService:
    """Every operation is scoped to the signed-in user's own farms."""

    @staticmethod
    def create(db: Session, data: CreateScanSessionSchema, user_id: int) -> tuple[ScanSession, bool]:
        """Returns (session, created). A retried request with the same client_request_id returns the original
        session instead of creating a second scan record."""
        farm = require_owned_farm(db, data.farm_id, user_id)
        if data.client_request_id:
            existing = db.query(ScanSession).filter(ScanSession.farm_id == farm.id,
                                                    ScanSession.client_request_id == data.client_request_id).first()
            if existing is not None:
                return existing, False

        new_session = ScanSession(
            farm_id=farm.id,
            scan_type=data.scan_type.value,
            batch_id=data.batch_id,
            client_request_id=data.client_request_id,
        )
        db.add(new_session)
        try:
            db.commit()
        except IntegrityError:           # a concurrent retry won the race: return its session
            db.rollback()
            existing = db.query(ScanSession).filter(ScanSession.farm_id == farm.id,
                                                    ScanSession.client_request_id == data.client_request_id).first()
            if existing is None:
                raise
            return existing, False
        db.refresh(new_session)

        NotificationService.create(
            db,
            CreateNotificationSchema(
                user_id=farm.user_id,
                title="Scan started",
                message=f"Scanning started for {farm.farm_name}.",
            ),
        )

        return new_session, True

    @staticmethod
    def find_by_id(db: Session, session_id: int, user_id: int) -> ScanSession:
        return require_owned_session(db, session_id, user_id)

    @staticmethod
    def find_by_farm_id(db: Session, farm_id: int, user_id: int) -> list[ScanSession]:
        require_owned_farm(db, farm_id, user_id)
        return db.query(ScanSession).filter(ScanSession.farm_id == farm_id).all()

    @staticmethod
    def get_all(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> list[ScanSession]:
        return (db.query(ScanSession).join(Farm, Farm.id == ScanSession.farm_id)
                .filter(Farm.user_id == user_id).order_by(ScanSession.id.desc())
                .offset(max(0, skip)).limit(max(1, min(limit, 200))).all())

    @staticmethod
    def update_status(db: Session, session_id: int, data: UpdateScanSessionStatusSchema, user_id: int) -> ScanSession:
        session = ScanSessionService.find_by_id(db, session_id, user_id)

        session.status = data.status.value

        if data.status in (ScanStatus.COMPLETED, ScanStatus.FAILED):
            session.finished_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def delete(db: Session, session_id: int, user_id: int) -> None:
        session = ScanSessionService.find_by_id(db, session_id, user_id)
        stored_files = ScanPhotoService.files_only_used_by(db, session_id)   # worked out while the rows still exist
        db.delete(session)
        db.commit()
        # Only files no other record still points at are removed; a storage hiccup never undoes the deletion.
        try:
            photo_storage.purge(stored_files)
        except Exception:
            logger.warning("scan %s deleted but some stored photos could not be removed", session_id, exc_info=True)
