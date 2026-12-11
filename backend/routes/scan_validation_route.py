"""Stateless, no-database scan validation for live camera frames and uploads.

Deterministic computer vision only: no external AI provider is called, so
polling this route costs no tokens.
"""
import logging
import os
import time
from contextlib import contextmanager
from threading import BoundedSemaphore

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from middleware.auth_middleware import get_current_user_id
from scan_cv.config import load_params
from services.knowledge_loader import load_knowledge
from services.scan_validation_service import MAX_BYTES, validate_image

router = APIRouter(prefix="/api/scan", tags=["Scan validation"])

logger = logging.getLogger("poultry.validate")

# One validation at a time by default: each decode+inference holds tens of MB on top of the
# ~330 MB model, and a small instance cannot afford two at once. Extra requests get a fast 429.
_gate = BoundedSemaphore(max(1, int(os.getenv("VALIDATION_MAX_CONCURRENT", "1") or 1)))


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
    final: bool = Form(False),
    _: int = Depends(get_current_user_id),
):
    contents = image.file.read(MAX_BYTES + 1)   # bounded: never buffer an unbounded body
    started = time.perf_counter()
    with _validation_capacity():
        result = validate_image(contents, mode, final=final)
    rec = result.get("recognition") or {}
    logger.info("validate mode=%s final=%s bytes=%d ms=%d accepted=%s verdict=%s source=%s ai_asked=%s evidence=%s",
                mode, final, len(contents), (time.perf_counter() - started) * 1000, result.get("accepted"),
                rec.get("verdict"), rec.get("source"), rec.get("ai_asked"), rec.get("evidence"))
    return result


@router.get("/runtime")
def runtime(_: int = Depends(get_current_user_id)):
    """Process memory vs the container limit and whether the detector is loaded (no secrets)."""
    from scan_cv import detector
    from utils.runtime_info import snapshot
    from services.measurement_status import model_diagnostics
    return {**snapshot(), "detector_loaded": detector._session is not None, "models": model_diagnostics()}
