import os

from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("AI_AGENTS_ENABLED", "false")  # tests never reach real providers unless they opt in
# The final completeness gate (services.assessment_gate) has its own tests (test_assessment_gate.py, which turn it on). The
# older suites assert how PARTIAL results are produced and stored, so they run with the gate off.
os.environ.setdefault("SCAN_COMPLETENESS_GATE", "false")
os.environ.setdefault("SCAN_SEGMENTATION", "false")   # real masks only in the tests that ask for them


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _deterministic_extrapolation_setting(request, monkeypatch):
    """Tests are deterministic about the experimental fat/oil extrapolation (code default: ON since 2026-12-15).
    By default a test runs with it OFF (the fitted 1.6-2.5 kg range only); a test opts in with monkeypatch.setenv, or marks
    itself `@pytest.mark.app_default_config` to run with the variable REMOVED, i.e. exactly what ordinary scanning uses."""
    if request.node.get_closest_marker("app_default_config"):
        monkeypatch.delenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", raising=False)
    else:
        monkeypatch.setenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "false")


def pytest_configure(config):
    config.addinivalue_line("markers", "app_default_config: run with the application's real default configuration (no test override)")


@pytest.fixture(autouse=True)
def _fresh_circuit_breaker():
    """The provider circuit breaker is process-wide state; a test that opens a circuit must not affect the next one."""
    from ai.resilience import breaker
    breaker.reset()
    yield
    breaker.reset()
