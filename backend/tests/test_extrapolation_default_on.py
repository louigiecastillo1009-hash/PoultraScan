"""Authorised experimental extrapolation: on by default, bounded, never negative, labelled, rollback works."""
import pytest

from services import fat_oil_engine as eng


@pytest.fixture(autouse=True)
def _default_env(monkeypatch):
    monkeypatch.delenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", raising=False)   # the code default, not the test pin


def test_the_code_default_is_enabled():
    assert eng.extrapolation_enabled() is True


@pytest.mark.parametrize("w", [0.8, 1.0, 1.4, 1.5, 1.6, 2.0, 2.5, 3.0, 3.4])
def test_every_weight_in_the_experimental_range_gets_fat_and_oil(w):
    r = eng.estimate_fat_oil(w, weight_source="visual_estimate")
    assert r["status"] == "OK", r["reason"]
    assert r["estimated_fat_g"] >= 0 and r["estimated_oil_g"] >= 0 and r["estimated_oil_ml"] >= 0
    assert r["estimated_oil_g"] <= r["estimated_fat_g"] <= w * 1000
    assert r["validated"] is False and r["experimental"] is True
    assert r["is_extrapolated"] is (not (1.6 <= r["processed_weight_kg"] <= 2.5))


@pytest.mark.parametrize("w", [0.7, 0.79, 3.5, 4.0])
def test_weights_outside_the_experimental_range_stay_unavailable_with_a_specific_reason(w):
    r = eng.estimate_fat_oil(w)
    assert r["estimated_fat_g"] is None and r["reason"] == "OIL_OUT_OF_EXPERIMENTAL_RANGE"


def test_the_research_range_still_uses_the_original_linear_regression():
    r = eng.estimate_fat_oil(2.0)
    assert r["regression_form"] == "linear" and r["is_extrapolated"] is False


def test_rollback_flag_restores_the_research_range(monkeypatch):
    monkeypatch.setenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "false")
    assert eng.estimate_fat_oil(1.4)["reason"] == "OIL_OUT_OF_RANGE"


def test_raw_weight_is_kept_and_the_regression_runs_on_the_truncated_value():
    r = eng.estimate_fat_oil(1.4999)
    assert r["raw_weight_kg"] == 1.4999 and r["processed_weight_kg"] == 1.4


def test_missing_weight_is_never_filled_in():
    assert eng.estimate_fat_oil(None)["status"] == "WEIGHT_UNAVAILABLE"
