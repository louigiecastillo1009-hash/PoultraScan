"""Adaptive fat/oil selection: linear inside the observed research range, experimental allometric outside it,
unavailable otherwise; physical consistency; reproducible training; the reported 0.938 kg scale scan."""
import ast
import copy
import json
import math
import os
from types import SimpleNamespace

import numpy as np
import pytest

from services import fat_oil_engine as eng
from services import fat_oil_science as S
from services import fat_oil_training as T
from services.ai_prediction_service import AIPredictionService
from services.oil_estimator import estimate_oil

FLAG = "ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION"
WEIGHTS = [0.5, 0.938, 1.0, 1.5, 1.599, 1.6, 1.601, 1.9, 2.0, 2.13, 2.499, 2.5, 2.501, 3.0, 4.0]


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("FAT_OIL_ESTIMATION_ENABLED", raising=False)
    monkeypatch.delenv("EXPERIMENTAL_FAT_OIL_MIN_KG", raising=False)
    monkeypatch.delenv("EXPERIMENTAL_FAT_OIL_MAX_KG", raising=False)
    monkeypatch.setenv(FLAG, "true")
    eng.reset_cache()
    yield
    eng.reset_cache()


def pw(w):
    """The processed (one-decimal truncated) weight the regression actually receives."""
    return float(S.truncate_weight_kg(w))


def est(w, src="scale_reading"):
    return eng.estimate_fat_oil(w, 0.0, src)


# ---- training: independent reproduction ------------------------------------------------------------------------
@pytest.fixture(scope="module")
def data():
    return T.load_dataset(T.DATASET_CSV)


def test_allometric_coefficients_are_reproduced_from_the_research_csv(data):
    fat, oil = T.fit_allometric(data["weight_kg"], data["fat_g"]), T.fit_allometric(data["weight_kg"], data["oil_g"])
    assert (fat["a"], fat["b"]) == pytest.approx((73.31501682, 1.29344294), abs=1e-6)
    assert (oil["a"], oil["b"]) == pytest.approx((12.89867792, 2.27147535), abs=1e-6)


def test_allometric_loocv_metrics_match_the_documented_values(data):
    fat = T.summarize(T.leave_one_out(data["weight_kg"], data["fat_g"], T.fit_allometric))
    oil = T.summarize(T.leave_one_out(data["weight_kg"], data["oil_g"], T.fit_allometric))
    assert fat["mape_pct"] == pytest.approx(2.2943, abs=1e-3) and oil["mape_pct"] == pytest.approx(5.5416, abs=1e-3)
    lin = T.summarize(T.leave_one_out(data["weight_kg"], data["fat_g"], T.fit_ols))
    assert lin["mape_pct"] == pytest.approx(2.8104, abs=1e-3)


@pytest.mark.parametrize("bad", [[0, 1, 2], [-1, 1, 2], [float("nan"), 1, 2], [float("inf"), 1, 2], [1, 2]])
def test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(bad):
    with pytest.raises(ValueError):
        T.fit_allometric(bad, [1, 2, 3][: len(bad)] if len(bad) != 2 else [1, 2])
    with pytest.raises(ValueError):
        T.fit_allometric([1, 2, 3], [0, 1, 2])


def test_artifacts_separate_observed_and_experimental_ranges_and_are_not_approved():
    for path in (T.ALLOMETRIC_FAT_ARTIFACT, T.ALLOMETRIC_OIL_ARTIFACT):
        with open(path, encoding="utf-8") as fh:
            a = json.load(fh)
        assert a["approval_status"] == "experimental" and a["sample_count"] == 5
        assert a["supported_input_range"]["live_weight_kg"] == [1.6, 2.5]
        assert a["experimental_calculation_range_kg"] == [0.8, 3.4]
        assert a["training_dataset_sha256"] and a["validation"]["metrics"]["mape_pct"] > 0
        assert eng.allometric_problems(a, "oil" if "oil" in path else "fat") == []


def test_research_dataset_rows_are_unchanged(data):
    assert list(data["weight_kg"]) == [2.5, 1.6, 1.9, 2.0, 2.1] or sorted(data["weight_kg"]) == [1.6, 1.9, 2.0, 2.1, 2.5]
    assert len(data["weight_kg"]) == 5


# ---- selection: scenarios A/B/C ---------------------------------------------------------------------------------
@pytest.mark.parametrize("w", [1.6, 1.601, 1.9, 2.0, 2.13, 2.499, 2.5])
def test_inside_observed_range_uses_the_existing_linear_models(w):
    r = est(w)
    assert r["regression_form"] == "linear" and r["method"] == "research_regression"
    assert r["is_extrapolated"] is False and r["within_observed_research_range"] is True
    assert r["raw_weight_kg"] == w and r["processed_weight_kg"] == pw(w)
    assert r["estimated_fat_g"] == pytest.approx(117.57009346 * pw(w) - 54.69158879, abs=0.006)
    assert r["estimated_oil_g"] == pytest.approx(71.58878505 * pw(w) - 79.00934579, abs=0.006)


@pytest.mark.parametrize("w", [0.8, 0.938, 1.0, 1.5, 1.599, 2.6, 3.0, 3.4])
def test_outside_observed_range_uses_allometric_and_is_flagged(w):
    r = est(w)
    assert r["regression_form"] == "allometric" and r["method"] == "allometric_regression"
    assert r["is_extrapolated"] is True and r["within_observed_research_range"] is False
    assert r["experimental"] is True and r["model_status"] == "experimental" and r["validated"] is False
    assert r["estimated_fat_g"] == pytest.approx(73.31501682 * pw(w) ** 1.29344294, abs=0.006)
    assert r["estimated_oil_g"] == pytest.approx(12.89867792 * pw(w) ** 2.27147535, abs=0.006)
    assert "beyond the current research weight range" in r["user_note"]


@pytest.mark.parametrize("w", [0.5, 0.79, 3.5, 4.0, 10.0])
def test_beyond_experimental_range_is_unavailable_with_a_specific_reason(w):
    r = est(w)
    assert r["status"] == "OUT_OF_EXPERIMENTAL_RANGE" and r["reason"] == "OIL_OUT_OF_EXPERIMENTAL_RANGE"
    assert r["estimated_oil_g"] is None and r["estimated_fat_g"] is None and r["estimated_oil_ml"] is None


def test_flag_off_keeps_the_original_range_guard(monkeypatch):
    monkeypatch.setenv(FLAG, "false")
    for w in (0.938, 1.599, 2.6, 3.0):
        r = est(w)
        assert r["status"] == "OUT_OF_SUPPORTED_RANGE" and r["reason"] == "OIL_OUT_OF_RANGE"
        assert r["estimated_oil_g"] is None
    assert est(2.0)["status"] == "OK"                      # in-range is unaffected by the flag


def test_flag_defaults_to_on_when_unset_and_false_rolls_back(monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    assert eng.extrapolation_enabled() is True
    monkeypatch.setenv(FLAG, "false")
    assert est(0.938)["status"] == "OUT_OF_SUPPORTED_RANGE"


def test_missing_allometric_artifact_only_disables_extrapolation():
    models = dict(eng.load_models()); models["allo_oil"] = None
    r = eng.estimate_fat_oil(0.938, 0.0, "scale_reading", models)
    assert r["status"] == "EXTRAPOLATION_MODEL_UNAVAILABLE" and r["estimated_oil_g"] is None
    assert eng.estimate_fat_oil(2.0, 0.0, "scale_reading", models)["status"] == "OK"


def test_experimental_range_override_cannot_exclude_the_observed_range(monkeypatch):
    monkeypatch.setenv("EXPERIMENTAL_FAT_OIL_MIN_KG", "1.8")        # would cut into 1.6-2.5: ignored
    assert est(0.938)["status"] == "OK"
    monkeypatch.delenv("EXPERIMENTAL_FAT_OIL_MIN_KG")
    monkeypatch.setenv("EXPERIMENTAL_FAT_OIL_MAX_KG", "3.0")        # valid: still contains the observed 2.5 kg
    assert est(3.2)["status"] == "OUT_OF_EXPERIMENTAL_RANGE" and est(2.9)["status"] == "OK"


# ---- the reported case, derived (never hard-coded) --------------------------------------------------------------
def test_reported_0938_scale_scan_is_recalculated_from_the_processed_weight_without_hardcoding():
    r = est(0.938)
    assert r["raw_weight_kg"] == 0.938 and r["processed_weight_kg"] == 0.9
    assert r["status"] == "OK" and r["is_extrapolated"] is True
    fat, oil = 73.31501682 * 0.9 ** 1.29344294, 12.89867792 * 0.9 ** 2.27147535
    assert (r["estimated_fat_g"], r["estimated_oil_g"], r["estimated_oil_ml"], r["estimated_oil_yield_pct"]) ==         pytest.approx((fat, oil, oil / 0.91, oil / fat * 100), abs=0.011)
    assert r["weight_provenance"] and r["density_g_ml"] == 0.91
    src = open(eng.__file__, encoding="utf-8").read()
    assert "0.938" not in src and "938" not in src


def test_linear_model_still_gives_the_negative_value_and_it_is_never_returned():
    lin = eng.load_models()["oil"]
    assert eng._predict("linear", lin, 0.938) < 0                  # the researchers' linear model is unchanged
    r = eng.estimate_fat_oil(0.938, 0.0, "scale_reading")
    assert r["estimated_oil_g"] > 0                                  # not clamped, not abs(): a different model applies


def test_raw_weight_is_preserved_and_the_regression_sees_only_the_processed_weight():
    r = est(1.962)
    assert (r["raw_weight_kg"], r["processed_weight_kg"], r["display_weight_kg"]) == (1.962, 1.9, 1.9)
    assert r["weight_processing_method"] == "truncate_one_decimal"
    assert r["estimated_oil_g"] == est(1.9)["estimated_oil_g"] == est(1.999)["estimated_oil_g"]
    assert est(1.962)["estimated_oil_g"] != est(2.0)["estimated_oil_g"]
    assert (r["estimated_fat_g"], r["estimated_oil_g"], r["estimated_oil_ml"], r["estimated_oil_yield_pct"]) ==         pytest.approx((168.69, 57.01, 62.65, 33.80), abs=0.011)          # projection in the task brief, derived live here


def test_oil_survives_when_health_is_unavailable():
    out = AIPredictionService._effective_values(
        SimpleNamespace(measured_weight_kg=0.938, measured_oil_ml=None, measured_fat_weight_g=None,
                        measured_oil_weight_g=None, weight_source=None, scale_px_per_cm=None,
                        weight_eligibility=None, validation_status=None, detected_chicken_id=1, tracking_id=1),
        None)
    assert out["oil_status"]["available"] is True and out["effective_oil_ml"] is not None
    assert out["fat_oil"]["is_extrapolated"] is True and out["fat_oil"]["prediction_method"] == "allometric_regression"


# ---- boundaries -------------------------------------------------------------------------------------------------
def test_boundary_jumps_between_the_two_forms_are_bounded_and_documented():
    """Hybrid selection is discontinuous where the observed range ends (compared at the exact boundary weights)."""
    m = eng.load_models()
    for edge in (1.6, 2.5):
        for key, limit in (("oil", 6.0), ("fat", 3.0)):
            lin = eng._predict("linear", m[key], edge)
            allo = eng._predict("allometric", m["allo_" + key], edge)
            assert abs(allo - lin) < limit


@pytest.mark.parametrize("raw,processed", [(0.938, 0.9), (1.248, 1.2), (1.299, 1.2), (1.568, 1.5), (1.689, 1.6),
                                           (1.962, 1.9), (1.999, 1.9), (2.13, 2.1), (2.599, 2.5), (2.5, 2.5)])
def test_truncation_never_rounds_up(raw, processed):
    assert float(S.truncate_weight_kg(raw)) == processed
    assert S.truncate_weight_kg(S.truncate_weight_kg(raw)) == S.truncate_weight_kg(raw)     # idempotent


@pytest.mark.parametrize("bad", [0, -1, float("nan"), float("inf"), -float("inf"), 0.09, 0.05, None, "abc", True])
def test_truncation_rejects_invalid_and_collapsed_weights(bad):
    with pytest.raises(ValueError):
        S.truncate_weight_kg(bad)


def test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated():
    r = est(0.09)
    assert r["status"] == "WEIGHT_UNAVAILABLE" and r["estimated_oil_g"] is None and r["raw_weight_kg"] == 0.09


def test_researcher_formulas_reproduce_chicken_6_and_the_rearrangement():
    assert S.individual_yield_pct(54, 162) == pytest.approx(33.33, abs=0.005)
    assert S.oil_volume_ml(54) == pytest.approx(59.34, abs=0.005)
    assert S.oil_mass_from_yield(162, S.individual_yield_pct(54, 162)) == pytest.approx(54)
    assert S.individual_yield_pct(54, 0) is None


def test_result_fields_come_from_one_pipeline_and_are_mutually_consistent():
    r = est(1.962)
    assert r["estimated_oil_ml"] == pytest.approx(r["estimated_oil_g"] / r["density_g_ml"], abs=0.006)
    assert r["estimated_oil_yield_pct"] == pytest.approx(r["estimated_oil_g"] / r["estimated_fat_g"] * 100, abs=0.02)
    rec = eng.public_record(eng.record_of(r))
    assert rec["processed_weight_kg"] == 1.9 and rec["raw_weight_kg"] == 1.962 and rec["architecture"] == "direct_linear"
    assert rec["estimated_oil_g"] == r["estimated_oil_g"] and "diagnostic" not in rec


# ---- physical consistency ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("w", WEIGHTS)
def test_every_available_estimate_is_physically_consistent_and_never_negative(w):
    r = est(w)
    if r["status"] != "OK":
        assert r["estimated_oil_g"] is None
        return
    assert r["estimated_fat_g"] >= 0 and r["estimated_oil_g"] >= 0 and r["estimated_oil_ml"] >= 0
    assert r["estimated_oil_g"] <= r["estimated_fat_g"] <= w * 1000
    assert 0 <= r["individual_yield_estimate_pct"] <= 100
    assert r["estimated_oil_ml"] == pytest.approx(r["estimated_oil_g"] / 0.91, abs=0.02)


@pytest.mark.parametrize("w", [None, "abc", float("nan"), float("inf"), -1.0, 0, 0.0])
def test_invalid_weight_is_unavailable(w):
    r = est(w)
    assert r["estimated_oil_g"] is None and r["status"] == "WEIGHT_UNAVAILABLE"


def test_inconsistent_models_are_withheld_not_clamped():
    models = copy.deepcopy(eng.load_models())
    models["allo_oil"]["coefficients"]["a"] = 5000.0              # oil >> fat
    r = eng.estimate_fat_oil(1.0, 0.0, "scale_reading", models)
    assert r["status"] == "INCONSISTENT" and r["estimated_oil_g"] is None


@pytest.mark.parametrize("mutate", [lambda m: m["coefficients"].update(a=-1), lambda m: m["coefficients"].update(b=float("nan")),
                                    lambda m: m.update(experimental_calculation_range_kg=[2.0, 1.0]),
                                    lambda m: m.update(approval_status="rejected")])
def test_invalid_allometric_artifact_is_rejected(mutate):
    with open(T.ALLOMETRIC_FAT_ARTIFACT, encoding="utf-8") as fh:
        m = json.load(fh)
    mutate(m)
    assert eng.allometric_problems(m, "fat")


def test_error_propagation_uses_the_power_law_derivative():
    r = eng.estimate_fat_oil(1.0, 0.1, "scale_reading")
    d = 12.89867792 * 2.27147535 * 1.0 ** (2.27147535 - 1) * 0.1
    assert r["error_range"]["high_g"] - r["estimated_oil_g"] == pytest.approx(d, abs=0.02)


# ---- no average yield, no extra providers -----------------------------------------------------------------------
def test_no_prediction_module_uses_an_average_yield():
    for mod in (eng, S):
        tree = ast.parse(open(mod.__file__, encoding="utf-8").read())
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not {x for x in names if "average" in x.lower() and "yield" in x.lower()}
        assert not {x for x in names if x.lower() in ("mean_yield", "avg_yield", "average_oil_yield")}


def test_estimation_makes_no_provider_or_network_calls(monkeypatch):
    import socket
    def boom(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(socket.socket, "connect", boom)
    assert est(0.938)["status"] == "OK"


def test_density_and_formulas_live_in_one_module():
    assert S.OIL_DENSITY_G_PER_ML == 0.91
    assert S.oil_volume_ml(100) == pytest.approx(109.89, abs=0.01)
    assert S.individual_yield_pct(100, 240) == pytest.approx(41.67, abs=0.01)
    assert est(2.0)["density_g_ml"] == S.OIL_DENSITY_G_PER_ML


def test_latency_is_negligible():
    import time
    t = time.perf_counter()
    for _ in range(2000):
        est(0.938)
    assert (time.perf_counter() - t) / 2000 < 0.001


def test_legacy_wrapper_returns_the_same_result():
    assert estimate_oil(0.938, 0.0, model={}, weight_source="scale_reading")["estimated_oil_g"] == est(0.938)["estimated_oil_g"]


def test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness():
    out = AIPredictionService._effective_values(
        SimpleNamespace(measured_weight_kg=1.568, measured_oil_ml=None, measured_fat_weight_g=None,
                        measured_oil_weight_g=None, weight_source=None, scale_px_per_cm=None,
                        weight_eligibility=None, validation_status=None, detected_chicken_id=1, tracking_id=1),
        None)
    assert out["effective_weight"] == 1.568                      # raw weight untouched for readiness/accuracy/research
    assert out["fat_oil"]["raw_weight_kg"] == 1.568 and out["fat_oil"]["processed_weight_kg"] == 1.5
    from utils.market_readiness import MARKET_TARGET_KG, assess_market_readiness
    assert MARKET_TARGET_KG == 1.5 and assess_market_readiness(1.568, True)["market_ready"] is True


def test_prediction_is_computed_from_the_artifact_not_looked_up_from_research_records():
    """Chicken 6 (1.9 kg) must get the fitted value (57.01 g / 62.65 mL), never its measured 54 g / 59.34 mL; the output
    must follow the artifact coefficients exactly; and unmeasured weights between research points interpolate smoothly."""
    r = est(1.9)
    assert r["estimated_oil_g"] == pytest.approx(71.58878505 * 1.9 - 79.00934579, abs=0.006) != 54
    assert r["estimated_oil_ml"] == pytest.approx(62.65, abs=0.006) and r["estimated_oil_ml"] != pytest.approx(59.3, abs=0.5)
    models = copy.deepcopy(eng.load_models())
    models["oil"]["coefficients"]["live_weight_kg"] += 10.0               # a different artifact -> a different answer
    shifted = eng.estimate_fat_oil(1.9, 0.0, "scale_reading", models)
    assert shifted["estimated_oil_g"] == pytest.approx(r["estimated_oil_g"] + 19.0, abs=0.01)
    a, b, c = est(1.7)["estimated_oil_g"], est(1.8)["estimated_oil_g"], est(1.9)["estimated_oil_g"]
    assert (b - a) == pytest.approx(c - b, abs=0.011)                     # linear between points that were never measured
    for mod in (eng, S):
        tree = ast.parse(open(mod.__file__, encoding="utf-8").read())
        imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} |                    {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        called = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
                  for n in ast.walk(tree) if isinstance(n, ast.Call)}
        literals = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        assert not imported & {"csv", "pandas", "sqlalchemy", "database"}
        assert "read_csv" not in called and "load_dataset" not in called
        assert not any("oil_yield_results" in v or "chicken_oil" in v for v in literals)


@pytest.mark.parametrize("raw,processed,form,proc_in,raw_in", [
    (1.599, 1.5, "allometric", False, False), (1.600, 1.6, "linear", True, True), (1.601, 1.6, "linear", True, True),
    (2.499, 2.4, "linear", True, True), (2.500, 2.5, "linear", True, True), (2.501, 2.5, "linear", True, False),
    (2.599, 2.5, "linear", True, False), (2.600, 2.6, "allometric", False, False)])
def test_boundary_selection_reports_raw_and_processed_range_status_separately(raw, processed, form, proc_in, raw_in):
    r = est(raw)
    assert (r["raw_weight_kg"], r["processed_weight_kg"], r["regression_form"]) == (raw, processed, form)
    assert r["within_observed_research_range"] is proc_in and r["raw_within_observed_research_range"] is raw_in
    assert r["is_extrapolated"] is (not proc_in)


@pytest.mark.parametrize("raw", [0.5, 0.75, 0.938, 1.0, 1.248, 1.568, 1.599])
def test_lighter_chickens_use_the_experimental_model_with_consistent_values(raw):
    r = est(raw)
    assert r["processed_weight_kg"] == float(S.truncate_weight_kg(raw)) and r["raw_weight_kg"] == raw
    if r["processed_weight_kg"] < 0.8:
        assert r["status"] == "OUT_OF_EXPERIMENTAL_RANGE" and r["estimated_oil_g"] is None
    else:
        assert r["regression_form"] == "allometric" and r["is_extrapolated"] is True and r["experimental"] is True
        assert 0 < r["estimated_oil_g"] <= r["estimated_fat_g"] <= r["processed_weight_kg"] * 1000
        assert r["estimated_oil_ml"] == pytest.approx(r["estimated_oil_g"] / 0.91, abs=1e-9)
        assert r["estimated_oil_yield_pct"] == pytest.approx(r["estimated_oil_g"] / r["estimated_fat_g"] * 100, abs=1e-9)


def test_values_keep_full_precision_so_the_frontend_formats_once():
    r = est(1.9)
    assert r["estimated_oil_ml"] == pytest.approx(62.647632741, abs=1e-6)       # not the 2-dp 62.65
    assert r["estimated_oil_yield_pct"] == pytest.approx(33.795013850, abs=1e-6)


def test_disabled_flag_never_falls_back_to_the_linear_model_for_out_of_range_weights(monkeypatch):
    monkeypatch.setenv(FLAG, "false")
    for raw in (0.938, 1.599, 2.6, 3.0):
        r = est(raw)
        assert r["status"] == "OUT_OF_SUPPORTED_RANGE" and r["estimated_oil_g"] is None and r["regression_form"] is None


def test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message():
    from utils.market_readiness import decide_market_readiness
    r = decide_market_readiness(1.962, "INSUFFICIENT_VISUAL_EVIDENCE")
    assert (r["market_status"], r["market_ready"], r["market_ready_label"]) == ("PENDING_ASSESSMENT", False, "Needs further checking")
    assert "weight meets the 1.5 kg target" in r["market_ready_note"].lower()
    assert "clearer photo" not in r["market_ready_note"]                 # the retake advice lives in the health section
    assert decide_market_readiness(1.4, "INSUFFICIENT_VISUAL_EVIDENCE")["market_status"] == "NOT_MARKET_READY"
    assert decide_market_readiness(1.568, "NO_VISIBLE_ABNORMALITIES")["market_ready"] is True   # raw weight, not truncated 1.5


@pytest.mark.parametrize("raw,processed,fat_trunc,ml_trunc,fat_2dp,ml_2dp", [
    (0.938, 0.9, 63, 11, 63.97, 11.16), (1.962, 1.9, 168, 62, 168.69, 62.65),
    (2.130, 2.1, 192, 78, 192.21, 78.38), (3.000, 3.0, 303, 171, 303.61, 171.90)])
def test_reference_cases_keep_full_precision_through_the_api_and_truncate_only_for_display(raw, processed, fat_trunc, ml_trunc, fat_2dp, ml_2dp):
    from schemas.ai_prediction_schema import MeasurementResponseSchema
    out = AIPredictionService._effective_values(
        SimpleNamespace(measured_weight_kg=raw, measured_oil_ml=None, measured_fat_weight_g=None, measured_oil_weight_g=None,
                        weight_source=None, scale_px_per_cm=None, weight_eligibility=None, validation_status=None,
                        detected_chicken_id=1, tracking_id=1), None)
    fields = set(MeasurementResponseSchema.model_fields)
    payload = {k: v for k, v in out.items() if k in fields}
    payload["detected_chicken_id"] = 1
    fo = json.loads(MeasurementResponseSchema(**payload).model_dump_json())["fat_oil"]       # what the frontend receives
    assert fo["processed_weight_kg"] == processed and fo["raw_weight_kg"] == raw
    assert math.floor(fo["estimated_fat_g"]) == fat_trunc and math.floor(fo["estimated_oil_ml"]) == ml_trunc
    assert fo["estimated_fat_g"] == pytest.approx(fat_2dp, abs=0.006) and fo["estimated_oil_ml"] == pytest.approx(ml_2dp, abs=0.006)
    assert fo["estimated_fat_g"] != round(fo["estimated_fat_g"], 2)                          # not pre-rounded for presentation
    # scientific relations hold on the UNtruncated values
    assert fo["estimated_oil_yield_pct"] == pytest.approx(fo["estimated_oil_g"] / fo["estimated_fat_g"] * 100, abs=1e-9)
    assert fo["estimated_oil_ml"] == pytest.approx(fo["estimated_oil_g"] / 0.91, abs=1e-9)
    assert fo["estimated_oil_yield_pct"] != pytest.approx(math.floor(fo["estimated_oil_ml"]) * 0.91 / math.floor(fo["estimated_fat_g"]) * 100, abs=1e-6)


def test_physical_validation_runs_on_unrounded_values():
    ok = eng.consistency_problems(1.9, 168.6916, 57.0093, 0.91)
    assert ok == []
    assert eng.consistency_problems(1.9, 57.0, 57.0000001, 0.91)            # oil a hair above fat is still rejected
