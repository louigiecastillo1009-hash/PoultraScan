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
