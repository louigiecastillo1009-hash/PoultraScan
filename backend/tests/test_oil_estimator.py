"""Oil mathematics, error propagation and shared evaluation metrics."""
import math

import pytest

from services.eval_metrics import absolute_percentage_error, classification_metrics, regression_metrics
from services.oil_estimator import (
    OilMeasurementError, estimate_oil, measured_yield_or_none, oil_yield_percent, to_grams,
)


def test_oil_yield_formula():
    assert oil_yield_percent(30, 120) == pytest.approx(25.0)
    assert oil_yield_percent(0, 50) == 0.0
    assert oil_yield_percent(50, 50) == pytest.approx(100.0)


@pytest.mark.parametrize("oil,fat", [(10, 0), (10, -5), (-1, 50), (60, 50), (None, 50), (10, None),
                                      ("abc", 50), (float("nan"), 50), (10, float("inf"))])
def test_invalid_measurements_raise_instead_of_returning_numbers(oil, fat):
    with pytest.raises(OilMeasurementError):
        oil_yield_percent(oil, fat)


def test_yield_is_none_unless_both_real_measurements_exist():
    assert measured_yield_or_none(None, 100) is None
    assert measured_yield_or_none(20, None) is None
    assert measured_yield_or_none(25, 100) == 25.0


def test_unit_conversion():
    assert to_grams(1.5, "kg") == 1500 and to_grams(250, "mg") == 0.25
    with pytest.raises(OilMeasurementError):
        to_grams(1, "lb")


def test_no_weight_means_no_oil_estimate_not_zero():
    for w in (None, 0, -1, float("nan")):
        r = estimate_oil(w, model={})
        assert r["method"] == "unavailable" and r["estimated_oil_ml"] is None and r["estimated_oil_g"] is None


def test_fixed_assumption_is_retired_and_research_regression_is_used():
    r = estimate_oil(2.0, model={})
    assert r["method"] == "research_regression" and r["validated"] is False and r["model_status"] == "experimental"
    assert r["estimated_oil_ml"] != round(2.0 * 1000 * 0.10 * 0.80 / 0.90)   # not the old 10% x 80% / 0.9 figure
    assert r["estimated_oil_ml"] == pytest.approx(r["estimated_oil_g"] / 0.91, abs=0.1)


def test_regression_model_used_inside_range_and_errors_propagate():
    model = {"version": "m1", "slope_g_per_kg": 50.0, "intercept_g": -10.0,
             "valid_range": {"weight_kg": [1.0, 3.0]}, "metrics": {"grouped_cv": {"mae_g": 5}}}
    r = estimate_oil(2.0, weight_error_kg=0.2, model=model)
    assert r["method"] == "regression" and r["estimated_oil_g"] == 90.0 and r["estimated_oil_ml"] is None
    assert r["error_range"]["low_g"] == 80.0 and r["error_range"]["high_g"] == 100.0  # |slope| * dW
    assert estimate_oil(2.0, model=model)["error_range"] is None  # unknown error stays unknown
    # outside the trained range: do not extrapolate silently
    r5 = estimate_oil(5.0, model=model)   # outside the approved model's range: never the old assumption
    assert r5["method"] == "unavailable" and r5["estimated_oil_ml"] is None and r5["reason"] == "OIL_OUT_OF_RANGE"


def test_error_range_scales_with_weight_error():
    r = estimate_oil(2.0, weight_error_kg=0.1, model={})
    assert r["error_range"]["high_g"] > r["estimated_oil_g"] > r["error_range"]["low_g"]
    assert r["error_range"]["high_g"] - r["estimated_oil_g"] == pytest.approx(71.58878505 * 0.1, abs=0.1)


# ---- metrics -----------------------------------------------------------------

def test_percentage_error_formula():
    assert absolute_percentage_error(1.1, 1.0) == pytest.approx(10.0)
    assert absolute_percentage_error(0.9, 1.0) == pytest.approx(10.0)
    with pytest.raises(ValueError):
        absolute_percentage_error(1, 0)


def test_regression_metrics_known_values():
    m = regression_metrics([1, 2, 3, 4], [1, 2, 3, 6])
    assert m["mae"] == 0.5 and m["rmse"] == pytest.approx(1.0)
    assert m["r2"] == pytest.approx(1 - 4 / 5)
    assert m["mape_pct"] == pytest.approx((0 + 0 + 0 + 50) / 4)
    assert regression_metrics([2, 2], [2, 2])["r2"] is None  # undefined, not 1.0
    with pytest.raises(ValueError):
        regression_metrics([], [])


def test_classification_metrics_counts_inconclusive_separately():
    expert = ["ABNORMAL", "ABNORMAL", "NORMAL", "NORMAL", "ABNORMAL"]
    system = ["ABNORMAL", "NORMAL", "ABNORMAL", "NORMAL", "INCONCLUSIVE"]
    m = classification_metrics(expert, system)
    assert (m["tp"], m["fn"], m["fp"], m["tn"], m["inconclusive"]) == (1, 1, 1, 1, 1)
    assert m["inconclusive_rate"] == 0.2 and m["accuracy"] == 0.5
    assert m["precision"] == 0.5 and m["recall"] == 0.5 and m["specificity"] == 0.5
    assert math.isclose(m["f1"], 0.5)


# ---- scripts (code-path checks on synthetic data; NOT accuracy claims) ---------

def _write_oil_csv(path, n_chickens):
    import csv
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["chicken_id", "live_weight_kg", "initial_fat_g", "extracted_oil_g"])
        for i in range(n_chickens):
            weight = 1.0 + 0.05 * i
            fat = 100 + 20 * i
            w.writerow([i, weight, fat, fat * 0.7])
            w.writerow([i, weight, fat, fat * 0.7])


def test_oil_fit_script_refuses_small_data_and_writes_model_otherwise(tmp_path):
    import json
    from scripts import fit_oil_model as fo
    csv_path, out = tmp_path / "o.csv", tmp_path / "m.json"
    _write_oil_csv(csv_path, 10)
    assert fo.main([str(csv_path), "--out", str(out)]) == 2 and not out.exists()
    _write_oil_csv(csv_path, 25)
    assert fo.main([str(csv_path), "--out", str(out)]) == 0
    model = json.loads(out.read_text())
    assert model["experimental"] is True and "grouped_cv" in model["metrics"]


def test_health_evaluation_script_compares_both_systems(tmp_path, capsys):
    import json
    from scripts import evaluate_health_screening as ev
    path = tmp_path / "l.csv"
    path.write_text(
        "image_id,expert_label,gemini_only_label,enhanced_label\n"
        "1,ABNORMAL,ABNORMAL,FURTHER_EXAMINATION_RECOMMENDED\n"
        "2,NORMAL,ABNORMAL,NO_VISIBLE_ABNORMALITIES\n"
        "3,ABNORMAL,NORMAL,RESCAN_REQUIRED\n")
    assert ev.main([str(path)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["enhanced"]["inconclusive"] == 1 and out["gemini_only"]["inconclusive"] == 0
    assert out["gemini_only"]["fp"] == 1 and out["enhanced"]["fp"] == 0


def test_evaluation_script_reports_only_measured_extras(tmp_path, capsys):
    import json
    from scripts import evaluate_health_screening as ev
    path = tmp_path / "m.csv"
    path.write_text("\n".join([
        "image_id,expert_label,gemini_only_label,enhanced_label,expert_market,enhanced_market,enhanced_tokens,enhanced_latency_ms",
        "1,NORMAL,NORMAL,NO_VISIBLE_ABNORMALITIES,MARKET_READY_PRELIMINARY,MARKET_READY_PRELIMINARY,1000,2000",
        "2,ABNORMAL,ABNORMAL,URGENT_VET_ASSESSMENT,PENDING_HEALTH_REVIEW,URGENT_EXAMINATION_REQUIRED,,3000",
    ]) + "\n")
    assert ev.main([str(path)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["enhanced"]["market_readiness"] == {"n": 2, "accuracy": 0.5}
    assert out["enhanced"]["tokens_per_scan"] == {"n": 1, "mean": 1000.0}      # blank is excluded, not zero
    assert out["enhanced"]["latency_ms"]["mean"] == 2500.0
    assert "market_readiness" not in out["gemini_only"] and "tokens_per_scan" not in out["gemini_only"]
