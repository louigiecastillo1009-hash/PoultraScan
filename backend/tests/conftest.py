import os

from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("AI_AGENTS_ENABLED", "false")  # tests never reach real providers unless they opt in
os.environ.setdefault("SCAN_SEGMENTATION", "false")   # real masks only in the tests that ask for them


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _production_default_for_experimental_extrapolation(monkeypatch):
    """A developer's local .env may enable the experimental fat/oil extrapolation; tests must not depend on it.
    Tests of that path opt in explicitly with monkeypatch.setenv."""
    monkeypatch.setenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "false")


@pytest.fixture(autouse=True)
def _fresh_circuit_breaker():
    """The provider circuit breaker is process-wide state; a test that opens a circuit must not affect the next one."""
    from ai.resilience import breaker
    breaker.reset()
    yield
    breaker.reset()
