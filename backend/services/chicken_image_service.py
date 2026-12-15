from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import os

from models.chicken_image import ChickenImage
from models.detected_chicken import DetectedChicken
from models.farm import Farm
from models.scan_session import ScanSession
from schemas.chicken_image_schema import CreateChickenImageSchema
from utils.ownership import require_owned_chicken

STATIC_ROOT = os.path.realpath("static")


def _is_inside_static(path: str) -> bool:
    """Only files under static/ may ever be removed from disk, whatever a stored URL says."""
    real = os.path.realpath(path)
    return real == STATIC_ROOT or real.startswith(STATIC_ROOT + os.sep)


class ChickenImageService:
    """Every operation is scoped to chickens that belong to the signed-in user's farms."""

    @staticmethod
    def _owned_query(db: Session, user_id: int):
        return (db.query(ChickenImage)
                .join(DetectedChicken, DetectedChicken.id == ChickenImage.detected_chicken_id)
                .join(ScanSession, ScanSession.id == DetectedChicken.scan_session_id)
                .join(Farm, Farm.id == ScanSession.farm_id)
                .filter(Farm.user_id == user_id))

    @staticmethod
    def create(db: Session, data: CreateChickenImageSchema, user_id: int) -> ChickenImage:
        require_owned_chicken(db, data.detected_chicken_id, user_id)
        url = data.image_url or ""
        if ".." in url.replace("\\", "/").split("/") or not url.lstrip("/").startswith("static/"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image location")
        new_image = ChickenImage(
            detected_chicken_id=data.detected_chicken_id,
            image_type=data.image_type.value,
            image_url=data.image_url
        )
        db.add(new_image)
        db.commit()
        db.refresh(new_image)
        return new_image

    @staticmethod
    def find_by_id(db: Session, image_id: int, user_id: int) -> ChickenImage:
        image = ChickenImageService._owned_query(db, user_id).filter(ChickenImage.id == image_id).first()
        if not image:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chicken image not found")
        return image

    @staticmethod
    def find_by_detected_chicken_id(db: Session, detected_chicken_id: int, user_id: int) -> list[ChickenImage]:
        require_owned_chicken(db, detected_chicken_id, user_id)
        return (
            db.query(ChickenImage)
            .filter(ChickenImage.detected_chicken_id == detected_chicken_id)
            .all()
        )

    @staticmethod
    def get_all(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> list[ChickenImage]:
        return ChickenImageService._owned_query(db, user_id).offset(max(0, skip)).limit(max(1, min(limit, 200))).all()

    @staticmethod
    def delete(db: Session, image_id: int, user_id: int) -> None:
        image = ChickenImageService.find_by_id(db, image_id, user_id)

        # also remove the physical file from disk, not just the DB row, but never a file outside static/
        file_path = image.image_url.lstrip("/")
        if _is_inside_static(file_path) and os.path.isfile(file_path):
            os.remove(file_path)

        db.delete(image)
        db.commit()
