"""Shared provider error type (kept separate so quota/provider modules can import it without cycles)."""
from __future__ import annotations


class ProviderError(Exception):
    """kind: quota | quota_daily | capacity | auth | payment | timeout | invalid | unavailable |
    unsupported | model_unavailable"""

    def __init__(self, kind: str, message: str = "", retry_after: float | None = None):
        super().__init__(f"{kind}: {message}" if message else kind)
        self.kind = kind
        self.retry_after = retry_after


# Failures that mean the PROVIDER should rest (not just one model).
PROVIDER_LEVEL_FAILURES = {"quota", "quota_daily", "capacity", "auth", "payment"}


def failure_kind(exc: BaseException) -> tuple[str, int | None]:
    """Map an SDK / HTTP exception to (ProviderError kind, HTTP status) WITHOUT reading its message or body.

    google-genai errors carry `.code`, the OpenAI SDK (used for OpenRouter) `.status_code`, httpx `.response`.
    Used to log WHY a provider failed (a 401 is a dead key, a 404 a delisted model, a 429 a quota) so operators are
    not left with a bare exception class name. The response body is deliberately never touched: it can echo request
    details."""
    status = next((v for v in (getattr(exc, "status_code", None), getattr(exc, "code", None),
                               getattr(getattr(exc, "response", None), "status_code", None)) if isinstance(v, int)), None)
    if status in (401, 403):
        return "auth", status
    if status == 402:
        return "payment", status
    if status == 429:
        return "quota", status
    if status in (404, 410):
        return "model_unavailable", status
    if status == 408:
        return "timeout", status
    if status in (400, 422):
        return "unsupported", status
    if status is not None and status >= 500:
        return "unavailable", status
    name = type(exc).__name__.lower()
    if "timeout" in name:
        return "timeout", None
    if "connect" in name or "network" in name:
        return "unavailable", None
    return "error", status
