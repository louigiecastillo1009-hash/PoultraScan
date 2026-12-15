from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from controllers.journal_entry_controller import JournalEntryController
from schemas.journal_entry_schema import CreateJournalEntrySchema, UpdateJournalEntrySchema
from middleware.auth_middleware import get_current_user_id

router = APIRouter(
    prefix="/api/journal-entries",
    tags=["Journal Entries"]
)

# Manual logging was removed: scans are saved automatically and farmers no longer type records. Existing entries are
# historical data and stay readable (GET); nothing here can create, edit or delete one any more.
MANUAL_LOGGING_REMOVED = "Manual logging is no longer available. Scans are saved automatically."


@router.post("/")
def create_journal_entry(
    data: CreateJournalEntrySchema,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    raise HTTPException(410, MANUAL_LOGGING_REMOVED)


@router.get("/")
def get_my_journal_entries(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return JournalEntryController.get_all(current_user_id, skip, limit, db)


@router.get("/farm/{farm_id}")
def get_journal_entries_by_farm(
    farm_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return JournalEntryController.get_by_farm(current_user_id, farm_id, skip, limit, db)


@router.get("/{entry_id}")
def get_journal_entry_by_id(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return JournalEntryController.get_by_id(current_user_id, entry_id, db)


@router.put("/{entry_id}")
def update_journal_entry(
    entry_id: int,
    data: UpdateJournalEntrySchema,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    raise HTTPException(410, MANUAL_LOGGING_REMOVED)


@router.delete("/{entry_id}")
def delete_journal_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    raise HTTPException(410, MANUAL_LOGGING_REMOVED)