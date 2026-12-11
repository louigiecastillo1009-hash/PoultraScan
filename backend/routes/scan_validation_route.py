"""Stateless, no-database scan validation for live camera frames and uploads.

Deterministic computer vision only: no external AI provider is called, so
polling this route costs no tokens.
"""
from contextlib import contextmanager
from threading import BoundedSemaphore

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from middleware.auth_middleware import get_current_user_id
from scan_cv.config import load_params
from services.knowledge_loader import load_knowledge
from services.scan_validation_service import validate_image

router = APIRouter(prefix="/api/scan", tags=["Scan validation"])

_gate = BoundedSemaphore(2)


@contextmanager
def _validation_capacity():
    if not _gate.acquire(blocking=False):
        raise HTTPException(429, "Validator is busy.", headers={"Retry-After": "2"})
    try:
        yield
    finally:
        _gate.release()


@router.get("/params")
def get_scan_params(_: int = Depends(get_current_user_id)):
    """Active experimental thresholds (read-only, for display and debugging)."""
    return load_params().to_public_dict()


@router.get("/reportable-symptoms")
def get_reportable_symptoms(_: int = Depends(get_current_user_id)):
    """Vocabulary for optional farmer-reported signs (served from the local knowledge base)."""
    kb = load_knowledge()
    return [{"id": s.id, "label": s.label} for s in kb.reportable.values()]


@router.post("/validate")
def validate_scan_image(
    image: UploadFile = File(...),
    mode: str = Form("multiple"),
    _: int = Depends(get_current_user_id),
):
    contents = image.file.read()
    with _validation_capacity():
        return validate_image(contents, mode)
