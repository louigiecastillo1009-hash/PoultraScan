"""Research-based collected-fat / extractable-oil engine: dataset, reproducible fitting, leave-one-out validation,
range + physical-consistency guards, weight provenance, provider independence, history and dataset separation."""
import copy
import json
import math
import os
import time
from types import SimpleNamespace

import numpy as np
import pytest

from services import fat_oil_engine as eng
from services import fat_oil_training as T
from services.ai_prediction_service import AIPredictionService
from services.oil_estimator import estimate_oil

FIVE = {  # Chicken ID: (live kg, collected fat g, extracted oil g, yield %, volume mL) - the researchers' document
    "Chicken 1": (2.5, 240, 100, 41.67, 109.9), "Chicken 5": (1.6, 136, 37, 27.21, 40.7),
    "Chicken 6": (1.9, 162, 54, 33.33, 59.3), "Chicken 8": (2.0, 184, 63, 34.24, 69.2),
    "Chicken 10": (2.1, 192, 74, 38.54, 81.3),
}


@pytest.fixture(autouse=True)
def _fresh_engine(monkeypatch):
    monkeypatch.delenv("FAT_OIL_ESTIMATION_ENABLED", raising=False)
    # the default (production) behaviour: no extrapolation. Tests of the experimental path opt in explicitly.
    monkeypatch.setenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "false")
    eng.reset_cache()
    yield
    eng.reset_cache()


@pytest.fixture(scope="module")
def data():
    return T.load_dataset()


# 1 ---- dataset integrity ------------------------------------------------------------------------------------
def test_dataset_matches_the_researchers_five_records(data):
    assert len(data["ids"]) == 5 and set(data["ids"]) == set(FIVE)
    for i, cid in enumerate(data["ids"]):
        w, fat, oil, y, v = FIVE[cid]
        assert (data["weight_kg"][i], data["fat_g"][i], data["oil_g"][i]) == (w, fat, oil)
        assert data["recorded_yield_pct"][i] == y and data["recorded_volume_ml"][i] == v
        assert data["density"][i] == 0.91


def test_recorded_derived_values_follow_the_research_formulas(data):
    assert np.allclose(T.yield_pct(data["oil_g"], data["fat_g"]), data["recorded_yield_pct"], atol=0.005)
    assert np.allclose(T.volume_ml(data["oil_g"], 0.91), data["recorded_volume_ml"], atol=0.05)


def test_metadata_keeps_density_as_documented_config_and_no_average_yield():
    meta = T.load_metadata()
    assert meta["research_density"]["value_g_per_ml"] == 0.91 and "assumption" in meta["research_density"]["kind"]
    assert not any("average_oil_yield" in k for k in json.dumps(meta).lower().split('"'))


# 2 & 3 ---- reproducible fitting ---------------------------------------------------------------------------
def test_fat_and_oil_coefficients_are_derived_from_the_dataset(data):
    fat, oil = T.fit_ols(data["weight_kg"], data["fat_g"]), T.fit_ols(data["weight_kg"], data["oil_g"])
    assert fat["slope"] == pytest.approx(117.57009346, abs=1e-7) and fat["intercept"] == pytest.approx(-54.69158879, abs=1e-7)
    assert oil["slope"] == pytest.approx(71.58878505, abs=1e-7) and oil["intercept"] == pytest.approx(-79.00934579, abs=1e-7)
    # independent cross-check with numpy's least squares
    assert np.polyfit(data["weight_kg"], data["fat_g"], 1)[0] == pytest.approx(fat["slope"])


def test_shipped_artifacts_match_a_fresh_fit_and_are_experimental(data, tmp_path):
    from scripts import fit_fat_oil_models as fit
    fo, oo = tmp_path / "fat.json", tmp_path / "oil.json"
    assert fit.main(["--fat-out", str(fo), "--oil-out", str(oo)]) == 0
    for shipped, fresh in ((T.FAT_ARTIFACT, fo), (T.OIL_ARTIFACT, oo)):
        a, b = json.load(open(shipped)), json.load(open(fresh))
        assert a["coefficients"] == b["coefficients"] and a["intercept"] == b["intercept"]
        assert a["approval_status"] == "experimental" and a["sample_count"] == 5
        assert a["training_dataset_sha256"] == T.sha256(T.DATASET_CSV)
        assert a["supported_input_range"]["live_weight_kg"] == [1.6, 2.5]
    assert json.load(open(T.OIL_ARTIFACT))["research_density_g_per_ml"] == 0.91


def test_fit_script_refuses_to_overwrite_an_approved_model(tmp_path):
    from scripts import fit_fat_oil_models as fit
    out = tmp_path / "fat.json"
    out.write_text(json.dumps({"approval_status": "approved"}))
    with pytest.raises(SystemExit):
        fit.main(["--fat-out", str(out), "--oil-out", str(tmp_path / "oil.json")])
    assert json.loads(out.read_text()) == {"approval_status": "approved"}


# 4 ---- leave-one-out ------------------------------------------------------------------------------------------
def test_each_fold_excludes_its_held_out_chicken_and_matches_reference(data):
    expected = {"fat": [129.35, 170.73, 179.56, 192.26, 237.07], "oil": [33.22, 57.93, 64.46, 70.60, 99.86]}
    for task, y in (("fat", data["fat_g"]), ("oil", data["oil_g"])):
        folds = T.leave_one_out(data["weight_kg"], y)
        for f in folds:
            assert f["held_out_index"] not in f["train_indices"] and len(f["train_indices"]) == 4
        by_w = {f["x"]: f["predicted"] for f in folds}
        for w, exp in zip(sorted(by_w), expected[task]):
            assert by_w[w] == pytest.approx(exp, abs=0.006)
        assert sum(f["extrapolated"] for f in folds) == 2          # only the 1.6 kg and 2.5 kg folds extrapolate


def test_loocv_aggregate_metrics_match_reference(data):
    fat = T.summarize(T.leave_one_out(data["weight_kg"], data["fat_g"]))
    oil = T.summarize(T.leave_one_out(data["weight_kg"], data["oil_g"]))
    assert (fat["mae"], fat["rmse"], fat["mape_pct"]) == pytest.approx((4.6034, 5.4566, 2.8104), abs=1e-3)
    assert fat["research_score_100_minus_mape"] == pytest.approx(97.1896, abs=1e-3)
    assert (oil["mae"], oil["rmse"], oil["mape_pct"]) == pytest.approx((2.5439, 2.9490, 4.9122), abs=1e-3)
    assert oil["research_score_100_minus_mape"] == pytest.approx(95.0878, abs=1e-3)
    assert fat["prediction_coverage"] == 1.0 and fat["max_abs_error"] > 0


def test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity(tmp_path):
    from scripts import benchmark_fat_oil_models as bench
    report = bench.run()
    assert report["scenario_b_predicted_weight"]["status"] == "PENDING"
    assert "NOT measured accuracy" in report["sensitivity_hypothetical_weight_error"]["per_100g_weight_error"]["label"]
    assert {"ols", "ridge", "through_origin", "interpolation", "allometric"} == set(report["exploratory_model_comparison"]["fat"])
    assert "average" not in json.dumps(report["exploratory_model_comparison"]).lower()


# 5 ---- research formulas ------------------------------------------------------------------------------------
def test_research_formulas_for_chicken_1():
    assert float(T.yield_pct(100, 240)) == pytest.approx(41.67, abs=0.005)
    assert float(T.volume_ml(100, 0.91)) == pytest.approx(109.9, abs=0.05)


# 6 ---- experimental prediction ------------------------------------------------------------------------------
def test_prediction_at_2kg_uses_the_stored_coefficients():
    r = estimate_oil(2.0, 0.0, model={}, weight_source="scale_reading")
    fat_m, oil_m = json.load(open(T.FAT_ARTIFACT)), json.load(open(T.OIL_ARTIFACT))
    fat = fat_m["intercept"] + fat_m["coefficients"]["live_weight_kg"] * 2.0
    oil = oil_m["intercept"] + oil_m["coefficients"]["live_weight_kg"] * 2.0
    assert r["estimated_fat_g"] == pytest.approx(fat, abs=0.05) and r["estimated_oil_g"] == pytest.approx(oil, abs=0.05)
    assert r["estimated_oil_ml"] == pytest.approx(oil / 0.91, abs=0.05) and r["density_g_ml"] == 0.91
    assert r["method"] == "research_regression" and r["model_status"] == "experimental"
    assert r["training_sample_count"] == 5 and r["supported_weight_range_kg"] == {"min": 1.6, "max": 2.5}
    assert r["weight_provenance"] == "measured"
    assert r["error_range"]["high_g"] == r["error_range"]["low_g"] == r["estimated_oil_g"]   # exact scale: zero weight error
    wide = estimate_oil(2.0, 0.1, model={})["error_range"]
    assert wide["high_g"] - wide["low_g"] == pytest.approx(2 * 71.58878505 * 0.1, abs=0.2)


def test_oil_is_predicted_directly_not_as_fat_times_a_fixed_yield():
    ys = {w: estimate_oil(w, model={})["estimated_oil_g"] / estimate_oil(w, model={})["estimated_fat_g"]
          for w in (1.7, 2.0, 2.4)}
    assert len({round(v, 3) for v in ys.values()}) == 3          # the implied yield varies with weight


def test_edge_weights_are_supported_inclusive():
    for w in (1.6, 2.5):
        assert estimate_oil(w, model={})["method"] == "research_regression"


# 7 & 8 ---- range -------------------------------------------------------------------------------------------
@pytest.mark.parametrize("w", [1.2, 1.59, 2.6, 3.0])
def test_outside_range_is_withheld_not_extrapolated_or_clamped(w):
    r = estimate_oil(w, model={})
    assert r["method"] == "unavailable" and r["estimated_oil_g"] is None and r["estimated_oil_ml"] is None
    assert r["estimated_fat_g"] is None and r["reason"] == "OIL_OUT_OF_RANGE" and r["status"] == "OUT_OF_SUPPORTED_RANGE"
    assert r["supported_weight_range_kg"] == {"min": 1.6, "max": 2.5}


def test_out_of_range_message_is_the_required_wording():
    from utils.user_messages import WEIGHT_OIL_REASONS
    assert WEIGHT_OIL_REASONS["OIL_OUT_OF_RANGE"][0] == "Oil estimate unavailable for this weight range."


# 9 ---- invalid weight ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("w", [0, -2.0, None, float("nan"), float("inf"), float("-inf"), "abc", "", True, [], {}])
def test_invalid_weight_never_produces_numbers(w):
    r = estimate_oil(w, model={})
    assert r["method"] == "unavailable" and r["estimated_oil_g"] is None and r["estimated_fat_g"] is None
    assert r["reason"] == "WEIGHT_UNAVAILABLE"


def test_numeric_string_weight_is_accepted():
    assert estimate_oil("2.0", model={})["method"] == "research_regression"


# 10 ---- physical consistency -------------------------------------------------------------------------------
def _models(fat_slope=None, fat_icpt=None, oil_slope=None, oil_icpt=None, density=None):
    m = {"fat": json.load(open(T.FAT_ARTIFACT)), "oil": json.load(open(T.OIL_ARTIFACT)), "problems": {}}
    if fat_slope is not None: m["fat"]["coefficients"]["live_weight_kg"] = fat_slope
    if fat_icpt is not None: m["fat"]["intercept"] = fat_icpt
    if oil_slope is not None: m["oil"]["coefficients"]["live_weight_kg"] = oil_slope
    if oil_icpt is not None: m["oil"]["intercept"] = oil_icpt
    if density is not None: m["oil"]["research_density_g_per_ml"] = density
    return m


@pytest.mark.parametrize("kwargs,needle", [
    (dict(oil_icpt=500.0), "exceeds predicted collected fat"),           # oil > fat
    (dict(oil_icpt=-500.0), "negative"),                                  # negative oil
    (dict(fat_icpt=-900.0), "negative"),                                  # negative fat
    (dict(fat_icpt=5000.0), "exceeds live body mass"),                    # fat > body mass
])
def test_physically_impossible_predictions_are_withheld_not_clamped(kwargs, needle):
    r = eng.estimate_fat_oil(2.0, models=_models(**kwargs))
    assert r["status"] == "INCONSISTENT" and r["reason"] == "OIL_INCONSISTENT"
    assert r["estimated_oil_g"] is None and r["estimated_fat_g"] is None and r["estimated_oil_ml"] is None
    assert needle in r["diagnostic"]          # cause kept for diagnostics only


def test_nan_coefficients_and_bad_density_are_rejected_at_load():
    bad = json.load(open(T.OIL_ARTIFACT)); bad["intercept"] = float("nan")
    assert eng.artifact_problems(bad, "oil")
    bad = json.load(open(T.OIL_ARTIFACT)); bad["research_density_g_per_ml"] = 0
    assert eng.artifact_problems(bad, "oil")
    bad = json.load(open(T.OIL_ARTIFACT)); bad["approval_status"] = "rejected"
    assert eng.artifact_problems(bad, "oil")
    assert eng.consistency_problems(2.0, 100.0, 50.0, float("inf"))


def test_every_in_range_prediction_is_consistent_and_finite():
    for w in np.linspace(1.6, 2.5, 91):
        r = estimate_oil(float(w), model={})
        assert r["method"] == "research_regression"
        vals = [r["estimated_fat_g"], r["estimated_oil_g"], r["estimated_oil_ml"]]
        assert all(math.isfinite(v) and v >= 0 for v in vals) and r["estimated_oil_g"] <= r["estimated_fat_g"]
        assert 0 <= r["individual_yield_estimate_pct"] <= 100


# 11 & 12 ---- weight source -------------------------------------------------------------------------------
def chicken(**kw):
    base = dict(measured_weight_kg=None, measured_oil_ml=None, calibrated_weight_kg=None, scale_px_per_cm=None)
    base.update(kw)
    return SimpleNamespace(**base)


def pred(ai_kg=None, **kw):
    return SimpleNamespace(estimated_weight=ai_kg, estimated_oil_ml=None, health_screening=None, **kw)


def test_user_weight_flows_into_fat_and_oil_as_measured():
    out = AIPredictionService._effective_values(chicken(measured_weight_kg=2.0), pred(1.7))
    assert out["effective_weight"] == 2.0 and out["estimated_fat_g"] is not None
    assert out["fat_oil"]["weight_provenance"] == "measured" and out["fat_oil"]["experimental"] is True  # model is experimental
    assert out["oil_method"] == "research_regression" and out["effective_oil_ml"] is not None
    assert out["fat_oil"]["weight_source"] == "user_measured"


def test_experimental_weight_provenance_propagates():
    out = AIPredictionService._effective_values(chicken(), pred(2.1))   # only the experimental AI estimate exists
    if out["effective_weight"] is not None:                              # (strict-weight mode may disable the AI weight)
        assert out["fat_oil"]["weight_provenance"] == "experimental_predicted"
        assert out["weight_experimental"] is True and out["fat_oil"]["experimental"] is True


# 13 ---- missing weight -------------------------------------------------------------------------------------
def test_missing_weight_withholds_fat_oil_without_touching_other_fields():
    out = AIPredictionService._effective_values(chicken(), pred(None))
    assert out["effective_weight"] is None and out["estimated_fat_g"] is None and out["effective_oil_ml"] is None
    assert out["oil_status"]["available"] is False and out["oil_status"]["reasons"][0]["code"] == "WEIGHT_UNAVAILABLE"
    assert "weight_status" in out and out["weight_status"]["available"] is False


def test_out_of_range_weight_reports_the_range_reason_and_keeps_weight():
    out = AIPredictionService._effective_values(chicken(measured_weight_kg=3.1), pred(None))
    assert out["effective_weight"] == 3.1 and out["effective_oil_ml"] is None
    assert out["oil_status"]["reasons"][0]["code"] == "OIL_OUT_OF_RANGE"


# 14 ---- provider outage --------------------------------------------------------------------------------------
def test_engine_needs_no_ai_provider_or_network(monkeypatch):
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENROUTER_API_KEY", "GROQ_API_KEY", "CLOUDFLARE_API_TOKEN"):
        monkeypatch.delenv(name, raising=False)
    import socket
    monkeypatch.setattr(socket.socket, "connect", lambda *a, **k: (_ for _ in ()).throw(OSError("network blocked")))
    assert estimate_oil(2.0, model={})["method"] == "research_regression"
    src = open(eng.__file__, encoding="utf-8").read()
    assert not any(w in src for w in ("import gemini", "openrouter", "groq", "requests", "httpx", "sklearn", "torch"))


# 15 & 16 ---- dataset separation / target leakage -----------------------------------------------------------
def test_research_sample_has_no_fat_or_oil_label_columns():
    from models.research_sample import ResearchSample
    names = {c.name for c in ResearchSample.__table__.columns}
    assert not any(("fat" in n or "oil" in n) for n in names)          # a weight-approved sample is never an oil label


def test_predicted_fat_and_oil_never_enter_the_research_export():
    from services import research_data
    src = open(research_data.__file__, encoding="utf-8").read()
    assert "estimated_oil" not in src and "estimated_fat" not in src and "fat_oil_estimate" not in src
    row = research_data.parse_row({"actual_weight_kg": "2.4", "initial_fat_g": "500", "extracted_oil_g": "175",
                                   "camera_distance_cm": "100", "age_days": "42", "chicken_id": "bird-7"})
    assert row["measured_fat_weight_g"] == 500 and row["measured_oil_weight_g"] == 175


def test_training_script_reads_only_the_measured_research_csv():
    src = open(T.__file__, encoding="utf-8").read()
    assert "estimated_" not in src.replace("estimated_target", "")


# 18 ---- history consistency ----------------------------------------------------------------------------------
def test_stored_prediction_reopens_with_identical_values_and_provenance():
    est = estimate_oil(2.1, None, model={}, weight_source="legacy_visual")
    stored = pred(2.1, estimated_oil_g=est["estimated_oil_g"], oil_method=est["method"],
                  estimated_fat_g=est["estimated_fat_g"],
                  fat_oil_estimate=json.dumps(eng.record_of(est, internal=True)))
    stored.estimated_oil_ml = est["estimated_oil_ml"]
    out = AIPredictionService._effective_values(chicken(), stored)
    if out["weight_method"] == "legacy_visual":
        assert (out["estimated_fat_g"], out["estimated_oil_g"], out["effective_oil_ml"]) == \
               (est["estimated_fat_g"], est["estimated_oil_g"], est["estimated_oil_ml"])
        assert out["fat_oil"]["oil_model_version"] == est["oil_model_version"]
        assert "diagnostic" not in out["fat_oil"]                              # backend-only; yield is a derived ratio


def test_older_assumption_rows_keep_their_original_values_and_are_labelled_legacy():
    old = pred(2.1, estimated_oil_g=None, oil_method="assumption", estimated_fat_g=None, fat_oil_estimate=None)
    old.estimated_oil_ml = 187
    out = AIPredictionService._effective_values(chicken(), old)
    if out["weight_method"] == "legacy_visual":
        assert out["effective_oil_ml"] == 187.0 and out["fat_oil"]["model_status"] == "legacy_unvalidated"


# 19 ---- disabling ---------------------------------------------------------------------------------------------
def test_disabled_flag_returns_unavailable_never_an_assumption(monkeypatch):
    monkeypatch.setenv("FAT_OIL_ESTIMATION_ENABLED", "false")
    r = estimate_oil(2.0, model={})
    assert r["method"] == "unavailable" and r["status"] == "DISABLED" and r["estimated_oil_ml"] is None
    assert r["reason"] == "OIL_MODEL_UNAVAILABLE"


def test_missing_or_corrupt_artifacts_disable_safely(tmp_path):
    bad = tmp_path / "bad.json"; bad.write_text("{not json")
    models = eng.load_models(str(tmp_path / "nope.json"), str(bad), use_cache=False)
    assert models["fat"] is None and models["oil"] is None and models["problems"]["oil"]
    r = eng.estimate_fat_oil(2.0, models=models)
    assert r["status"] == "MODEL_UNAVAILABLE" and r["estimated_oil_ml"] is None


# 26 ---- performance ------------------------------------------------------------------------------------------
def test_inference_is_constant_time_and_artifacts_are_small():
    estimate_oil(2.0, model={})                                   # warm the cache
    t = time.perf_counter()
    for _ in range(2000):
        estimate_oil(2.0, 0.1, model={}, weight_source="scale_reading")
    per_call_ms = (time.perf_counter() - t) / 2000 * 1000
    assert per_call_ms < 1.0
    assert os.path.getsize(T.FAT_ARTIFACT) + os.path.getsize(T.OIL_ARTIFACT) < 16 * 1024


def test_no_average_oil_yield_constant_in_the_active_engine():
    import ast
    tree = ast.parse(open(eng.__file__, encoding="utf-8").read())
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    assert not any(("average" in n.lower() or "avg" in n.lower() or "ratio" in n.lower() or "rendering" in n.lower())
                   for n in names)
    consts = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)}
    assert not consts & {0.1, 0.8, 0.9, 0.7}        # none of the old assumption factors, no yield constant


# 17/18 ---- API contract: the edit response and history both carry the fat/oil fields ------------------------------
def test_measurement_response_schema_exposes_fat_oil_fields_so_edits_do_not_leave_stale_values():
    from schemas.ai_prediction_schema import MeasurementResponseSchema, MeasurementSchema
    fields = set(MeasurementResponseSchema.model_fields)
    assert {"oil_method", "estimated_oil_g", "estimated_fat_g", "fat_oil"} <= fields
    out = AIPredictionService._effective_values(chicken(measured_weight_kg=2.2), pred(None))
    payload = {k: v for k, v in out.items() if k in fields}
    payload["detected_chicken_id"] = 1
    dumped = MeasurementResponseSchema(**payload).model_dump()
    assert dumped["oil_method"] == "research_regression" and dumped["estimated_fat_g"] == out["estimated_fat_g"]
    assert "diagnostic" not in (dumped["fat_oil"] or {})
    # a later out-of-range weight overwrites (not keeps) the previous estimate
    out2 = AIPredictionService._effective_values(chicken(measured_weight_kg=3.4), pred(None))
    assert out2["estimated_fat_g"] is None and out2["oil_method"] == "unavailable"
