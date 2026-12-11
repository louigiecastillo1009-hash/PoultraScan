"""Research data collection: export scan measurements as CSV and import actual measurements back."""
from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from database.database import get_db
from middleware.auth_middleware import get_current_user_id
from services import research_data

router = APIRouter(prefix="/api/research", tags=["research"])


@router.get("/measurements.csv")
def export_measurements(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    body = research_data.to_csv(research_data.export_rows(db, user_id))
    return Response(body, media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="poultry_scan_measurements.csv"'})


@router.post("/measurements/import")
def import_measurements(csv_text: str = Body(..., media_type="text/csv", max_length=2_000_000),
                        user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    try:
        return research_data.import_csv(db, user_id, csv_text)
    except research_data.RowError as error:
        raise HTTPException(422, str(error))
