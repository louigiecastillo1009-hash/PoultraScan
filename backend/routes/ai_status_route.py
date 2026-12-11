"""Read-only AI provider status for operators: configuration, cooldowns and usage counters.

Counters are per server process and reset on restart. Secrets are never included.
"""
from fastapi import APIRouter, Depends

from ai.orchestrator import get_orchestrator
from middleware.auth_middleware import get_current_user_id

router = APIRouter(prefix="/api/ai", tags=["AI status"])


@router.get("/status")
def ai_status(_: int = Depends(get_current_user_id)):
    return get_orchestrator().status()
