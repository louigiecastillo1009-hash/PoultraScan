from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session

from database.database import get_db
from middleware.auth_middleware import get_current_user_id
from services.scan_photo_service import ScanPhotoService

# Photographs are never served from /static: every byte goes through an owner check first.
router = APIRouter(tags=["Scan Photos"])

# The stored files never change (a retake gets a new name), so the browser may keep them; "private" keeps shared caches out.
_HEADERS = {"Cache-Control": "private, max-age=86400", "X-Content-Type-Options": "nosniff"}


def _respond(content, media_type: str):
    if isinstance(content, str):
        return FileResponse(content, media_type=media_type, headers=_HEADERS)
    return Response(content, media_type=media_type, headers=_HEADERS)


@router.get("/api/scan-sessions/{session_id}/photos")
def list_scan_photos(session_id: int, db: Session = Depends(get_db), current_user_id: int = Depends(get_current_user_id)):
    return ScanPhotoService.list_for_session(db, session_id, current_user_id)


@router.get("/api/scan-sessions/{session_id}/photos/{photo_id}/file")
def get_scan_photo_file(
    session_id: int,
    photo_id: int,
    size: str = Query("full", pattern="^(thumb|medium|full)$"),
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    photo = ScanPhotoService.find_photo(db, session_id, photo_id, current_user_id)
    return _respond(*ScanPhotoService.read(photo.image_url, size))


@router.get("/api/chicken-images/{image_id}/file")
def get_chicken_crop_file(
    image_id: int,
    size: str = Query("thumb", pattern="^(thumb|medium|full)$"),
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    image = ScanPhotoService.find_crop(db, image_id, current_user_id)
    return _respond(*ScanPhotoService.read(image.image_url, size))
