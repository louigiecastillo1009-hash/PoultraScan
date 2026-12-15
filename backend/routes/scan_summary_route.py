from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from controllers.scan_summary_controller import ScanSummaryController
from schemas.scan_summary_schema import CreateScanSummarySchema, UpdateScanSummarySchema
from middleware.auth_middleware import get_current_user_id
from models.scan_summary import ScanSummary
from utils.ownership import owned_session_ids, require_owned_session

router = APIRouter(
    prefix="/api/scan-summaries",
    tags=["Scan Summaries"]
)


def _own_summary(db: Session, summary_id: int, user_id: int) -> None:
    """404 unless the summary belongs to a scan on one of the caller's farms."""
    summary = db.query(ScanSummary.scan_session_id).filter(ScanSummary.id == summary_id).first()
    if summary is None:
        raise HTTPException(404, "Scan summary not found")
    require_owned_session(db, summary.scan_session_id, user_id)


@router.post("/")
def create_scan_summary(
    data: CreateScanSummarySchema,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    require_owned_session(db, data.scan_session_id, current_user_id)
    return ScanSummaryController.create(data, db)


@router.get("/history/me")
def get_my_scan_history(
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
    farm_id: int | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return ScanSummaryController.get_history(
        current_user_id, skip, limit, db, search, farm_id, date_from, date_to
    )

@router.get("/dashboard/me")
def get_my_dashboard_stats(
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return ScanSummaryController.get_dashboard_stats(current_user_id, db)


@router.get("/{summary_id}")
def get_scan_summary_by_id(
    summary_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    _own_summary(db, summary_id, current_user_id)
    return ScanSummaryController.get_by_id(summary_id, db)


@router.get("/session/{scan_session_id}")
def get_scan_summary_by_session(
    scan_session_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    require_owned_session(db, scan_session_id, current_user_id)
    return ScanSummaryController.get_by_scan_session_id(scan_session_id, db)


@router.get("/")
def get_all_scan_summaries(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return ScanSummaryController.get_all(skip, limit, db, owned_session_ids(db, current_user_id))


@router.put("/{summary_id}")
def update_scan_summary(
    summary_id: int,
    data: UpdateScanSummarySchema,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    _own_summary(db, summary_id, current_user_id)
    return ScanSummaryController.update(summary_id, data, db)


@router.delete("/{summary_id}")
def delete_scan_summary(
    summary_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    _own_summary(db, summary_id, current_user_id)
    return ScanSummaryController.delete(summary_id, db)


@router.post("/generate/{scan_session_id}")
def generate_scan_summary(
    scan_session_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    require_owned_session(db, scan_session_id, current_user_id)
    return ScanSummaryController.generate_for_session(scan_session_id, db)