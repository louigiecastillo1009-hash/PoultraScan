"""Reading back the photographs saved with a scan. Every lookup is scoped to the signed-in user's farms, and nothing
here runs any analysis: boxes and sizes come from what was stored when the scan was made."""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.chicken_image import ChickenImage
from models.detected_chicken import DetectedChicken
from models.scan_photo import ScanPhoto
from services.chicken_image_service import ChickenImageService
from utils import photo_storage
from utils.ownership import require_owned_session

ANGLE_LABELS = {"FRONT": "Front", "BACK": "Back", "LEFT": "Left", "RIGHT": "Right", "SIDE": "Side", "TOP": "Top"}


def photo_file_url(session_id: int, photo_id: int, size: str = "thumb") -> str:
    return f"/api/scan-sessions/{session_id}/photos/{photo_id}/file?size={size}"


class ScanPhotoService:

    @staticmethod
    def primary_photo_ids(db: Session, session_ids: list[int]) -> dict[int, int]:
        """The photo that represents each scan in a list: its first saved photo (the group photo of a multi-chicken scan,
        the side photo of an Enhanced scan), only when its file can really be read back. One query for the whole page."""
        if not session_ids:
            return {}
        rows = (db.query(ScanPhoto.id, ScanPhoto.scan_session_id, ScanPhoto.image_url)
                .filter(ScanPhoto.scan_session_id.in_(session_ids)).order_by(ScanPhoto.id).all())
        chosen: dict[int, int] = {}
        for photo_id, session_id, image_url in rows:
            if session_id not in chosen and photo_storage.probably_available(image_url):
                chosen[session_id] = photo_id
        return chosen

    @staticmethod
    def list_for_session(db: Session, session_id: int, user_id: int) -> list[dict]:
        """Photos of one scan with their size and the stored detections drawn on them."""
        require_owned_session(db, session_id, user_id)
        photos = db.query(ScanPhoto).filter(ScanPhoto.scan_session_id == session_id).order_by(ScanPhoto.id).all()
        chickens = db.query(DetectedChicken).filter(DetectedChicken.scan_session_id == session_id).all()
        by_photo: dict[int | None, list[DetectedChicken]] = {}
        for chicken in chickens:
            by_photo.setdefault(chicken.scan_photo_id, []).append(chicken)
        # Detections saved before photos were linked belong to the one photo of that scan, when there is exactly one.
        if len(photos) == 1 and None in by_photo:
            by_photo.setdefault(photos[0].id, []).extend(by_photo.pop(None))

        result = []
        for photo in photos:
            path = photo_storage.local_path(photo.image_url)
            available = photo_storage.probably_available(photo.image_url)
            size = photo_storage.dimensions(path) if path and photo_storage.exists_locally(photo.image_url) else None
            detections = []
            for chicken in by_photo.get(photo.id, []):
                values = (chicken.bounding_box_x, chicken.bounding_box_y, chicken.bounding_box_width, chicken.bounding_box_height)
                if any(value is None for value in values) or not (values[2] > 0 and values[3] > 0):
                    continue
                detections.append({
                    "detected_chicken_id": chicken.id, "tracking_id": chicken.tracking_id,
                    "confidence": float(chicken.confidence) if chicken.confidence is not None else None,
                    # centre x/y with width/height, in pixels of the stored photograph
                    "bounding_box": {"x": values[0], "y": values[1], "width": values[2], "height": values[3]},
                })
            result.append({
                "photo_id": photo.id,
                "angle": photo.angle,
                "label": ANGLE_LABELS.get((photo.angle or "").upper(), photo.angle),
                "available": available,
                "width": size[0] if size else None,
                "height": size[1] if size else None,
                "thumbnail_url": photo_file_url(session_id, photo.id, "thumb") if available else None,
                "url": photo_file_url(session_id, photo.id, "full") if available else None,
                "detections": detections,
            })
        return result

    @staticmethod
    def find_photo(db: Session, session_id: int, photo_id: int, user_id: int) -> ScanPhoto:
        require_owned_session(db, session_id, user_id)
        photo = (db.query(ScanPhoto).filter(ScanPhoto.id == photo_id, ScanPhoto.scan_session_id == session_id).first())
        if photo is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found")
        return photo

    @staticmethod
    def find_crop(db: Session, image_id: int, user_id: int) -> ChickenImage:
        return ChickenImageService.find_by_id(db, image_id, user_id)

    @staticmethod
    def read(image_url: str, size: str) -> tuple[bytes | str, str]:
        """(path or bytes, media type) for a stored photo. 404 when the file can no longer be found anywhere."""
        if size not in ("thumb", "medium", "full"):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unknown size")
        path = photo_storage.resolve(image_url)
        if not path:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo is no longer available")
        if size == "full":
            media = "image/png" if path.lower().endswith(".png") else "image/webp" if path.lower().endswith(".webp") else "image/jpeg"
            return path, media
        try:
            return photo_storage.derived_jpeg(path, size), "image/jpeg"
        except Exception:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo is no longer available")

    @staticmethod
    def files_only_used_by(db: Session, session_id: int) -> list[str]:
        """Stored files (photos and chicken crops) that belong to this scan and to no other record, so they can be removed
        with it. Call before deleting the scan, while its rows still exist."""
        own = [row[0] for row in db.query(ScanPhoto.image_url).filter(ScanPhoto.scan_session_id == session_id).all()]
        own += [row[0] for row in (db.query(ChickenImage.image_url)
                                   .join(DetectedChicken, DetectedChicken.id == ChickenImage.detected_chicken_id)
                                   .filter(DetectedChicken.scan_session_id == session_id).all())]
        if not own:
            return []
        wanted = set(own)
        shared = {row[0] for row in db.query(ScanPhoto.image_url)
                  .filter(ScanPhoto.image_url.in_(wanted), ScanPhoto.scan_session_id != session_id).all()}
        shared |= {row[0] for row in (db.query(ChickenImage.image_url)
                                      .join(DetectedChicken, DetectedChicken.id == ChickenImage.detected_chicken_id)
                                      .filter(ChickenImage.image_url.in_(wanted), DetectedChicken.scan_session_id != session_id).all())}
        return [url for url in dict.fromkeys(own) if url not in shared]
