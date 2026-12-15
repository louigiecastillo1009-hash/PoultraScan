"""One place for "does this record belong to the signed-in user?". Unknown and foreign records both answer 404, so a
response never confirms that another farmer's record exists."""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.detected_chicken import DetectedChicken
from models.farm import Farm
from models.scan_session import ScanSession


def require_owned_farm(db: Session, farm_id: int, user_id: int) -> Farm:
    farm = db.query(Farm).filter(Farm.id == farm_id, Farm.user_id == user_id).first()
    if farm is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Farm not found")
    return farm


def require_owned_session(db: Session, session_id: int, user_id: int) -> ScanSession:
    session = (db.query(ScanSession).join(Farm, Farm.id == ScanSession.farm_id)
               .filter(ScanSession.id == session_id, Farm.user_id == user_id).first())
    if session is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scan session not found")
    return session


def require_owned_chicken(db: Session, chicken_id: int, user_id: int) -> DetectedChicken:
    chicken = (db.query(DetectedChicken).join(ScanSession, ScanSession.id == DetectedChicken.scan_session_id)
               .join(Farm, Farm.id == ScanSession.farm_id)
               .filter(DetectedChicken.id == chicken_id, Farm.user_id == user_id).first())
    if chicken is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Chicken observation not found")
    return chicken


def owned_session_ids(db: Session, user_id: int):
    """SELECT of the signed-in user's scan-session ids, for `.in_()` scoping of list endpoints."""
    return (select(ScanSession.id).join(Farm, Farm.id == ScanSession.farm_id).where(Farm.user_id == user_id))
