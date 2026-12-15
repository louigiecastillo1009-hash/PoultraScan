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


@router.get("/accuracy")
def scanner_accuracy(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Error of the scanner's ORIGINAL predictions against actual scale weights, from your own scans."""
    from services import accuracy
    rows = research_data.export_rows(db, user_id)
    result = accuracy.evaluate(rows)
    result["chickens_with_actual_weight"] = sum(1 for r in rows if r.get("actual_weight_kg"))
    result["note"] = ("Scanner Accuracy Score = 100 - MAPE (research-defined; not classification accuracy). "
                      "Meaningful only for independently weighed birds; small samples are not evidence.")
    return result


# ---- Research dataset collection: automatic, human-validated (Accept / Reject). Never trains or activates a model. ----
from pydantic import BaseModel, Field  # noqa: E402
from services import research_collection  # noqa: E402


class SampleReview(BaseModel):
    decision: str = Field(pattern="^(ACCEPTED|REJECTED)$")
    reason: str | None = Field(default=None, max_length=120)


@router.get("/scan/{scan_id}/samples")
def scan_research_samples(scan_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Research state of each chicken in one scan (collected automatically; reuses stored scan data, no AI calls)."""
    return {"samples": research_collection.for_scan(db, user_id, scan_id)}


@router.post("/scan/{scan_id}/review")
def review_scan_samples(scan_id: int, body: SampleReview, user_id: int = Depends(get_current_user_id),
                        db: Session = Depends(get_db)):
    """Accept or reject every chicken of ONE scan (the "Regression Data" buttons). Owner-only; never trains a model."""
    try:
        return {"samples": research_collection.review_scan(db, user_id, scan_id, body.decision, body.reason)}
    except LookupError as error:
        raise HTTPException(404, str(error))


@router.get("/samples/by-chickens")
def research_samples_by_chickens(ids: str, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Research state for the chickens on the results screen (ids=1,2,3). Reuses stored scan data; no AI calls."""
    try:
        chicken_ids = [int(x) for x in ids.split(",") if x.strip()]
    except ValueError:
        raise HTTPException(422, "ids must be comma-separated numbers")
    return {"samples": research_collection.for_chickens(db, user_id, chicken_ids)}


@router.post("/samples/{sample_id}/review")
def review_research_sample(sample_id: int, body: SampleReview, user_id: int = Depends(get_current_user_id),
                           db: Session = Depends(get_db)):
    try:
        sample = research_collection.review(db, user_id, sample_id, body.decision, body.reason)
    except LookupError as error:
        raise HTTPException(404, str(error))
    except research_collection.NotEligible as error:
        raise HTTPException(409, {"message": "This record can no longer be reviewed.", "reasons": error.reasons})
    return research_collection._public(sample)


@router.get("/samples/{sample_id}/history")
def research_sample_history(sample_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    try:
        return {"events": research_collection.history(db, user_id, sample_id)}
    except LookupError as error:
        raise HTTPException(404, str(error))


@router.get("/samples/stats")
def research_sample_stats(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    return research_collection.stats(db, user_id)


@router.get("/samples/approved.csv")
def approved_research_csv(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """Generated from the database: ACCEPTED + ELIGIBLE samples only. Used by scripts/sync_research_dataset.py."""
    rows = research_collection.approved_rows(db, user_id)
    return Response(research_collection.to_csv(rows), media_type="text/csv",
                    headers={"X-Dataset-Version": research_collection.dataset_version(rows),
                             "X-Dataset-Rows": str(len(rows)), "Cache-Control": "no-store"})
