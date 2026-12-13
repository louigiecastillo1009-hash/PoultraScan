"""Regression workflow: activation guard, CSV export/import validation, fitting, evaluation.

All data here is SYNTHETIC and exists only to exercise the software. None of these numbers are
experimental results and nothing here says anything about real chicken accuracy.
"""
import csv
import json

import numpy as np
import pytest

from scan_cv import weight_model
from services import eval_metrics, oil_estimator, research_data

# A structurally valid artifact (synthetic: for activation-guard tests only).
VALID = {"intercept": -5.5, "coef_log_length": 1.0, "coef_log_width": 1.0,
         "valid_range": {"length_cm": [15, 45]}, "trained_on": {"chickens": 30, "photos": 60},
         "metrics": {"grouped_cv": {"r2": 0.8, "mape_pct": 9.0, "mae_kg": 0.2}}}


# ---- formulas -----------------------------------------------------------------------------

def test_research_formulas():
    assert eval_metrics.absolute_percentage_error(2.2, 2.0) == pytest.approx(10.0)
    m = eval_metrics.regression_metrics([2.0, 3.0], [2.2, 2.7])
    assert m["mape_pct"] == pytest.approx(10.0)                         # mean of 10% and 10%
    assert m["scanner_accuracy_score_pct"] == pytest.approx(90.0)       # 100 - MAPE
    assert oil_estimator.oil_yield_percent(175, 500) == 35.0             # the owner's worked example
    with pytest.raises(Exception):
        oil_estimator.oil_yield_percent(600, 500)                        # oil cannot exceed fat
    with pytest.raises(Exception):
        oil_estimator.oil_yield_percent(10, 0)                           # no division by zero


# ---- activation guard -----------------------------------------------------------------------

def _write(tmp_path, model):
    path = tmp_path / "weight_model.json"
    path.write_text(json.dumps(model) if not isinstance(model, str) else model)
    return str(path)


def test_a_valid_weight_artifact_activates_and_predicts(tmp_path):
    path = _write(tmp_path, VALID)
    model = weight_model.load_model(path)
    assert model is not None and weight_model.last_problems() == []
    out = weight_model.predict_weight({"body_length_cm": 30.0, "body_width_cm": 20.0}, model)
    assert out["method"] == "calibrated_regression" and out["weight_kg"] == pytest.approx(2.452, abs=0.01)


@pytest.mark.parametrize("mutate,expect", [
    (lambda m: m.pop("intercept"), "intercept"),
    (lambda m: m.update(coef_log_width=float("nan")), "coef_log_width"),
    (lambda m: m.update(valid_range={"length_cm": [50, 10]}), "valid_range"),
    (lambda m: m.update(trained_on={"chickens": 5}), "fewer than"),
    (lambda m: m["metrics"]["grouped_cv"].update(r2=-0.2), "R2"),
    (lambda m: m.pop("metrics"), "R2"),
])
def test_incomplete_or_unsupported_weight_artifacts_are_never_activated(tmp_path, mutate, expect):
    import copy
    model = copy.deepcopy(VALID)
    mutate(model)
    path = _write(tmp_path, json.dumps(model, allow_nan=True))
    assert weight_model.load_model(path) is None
    assert any(expect in p for p in weight_model.last_problems())


def test_unreadable_artifact_is_rejected_not_crashing(tmp_path):
    assert weight_model.load_model(_write(tmp_path, "{not json")) is None
    assert weight_model.last_problems()


def test_oil_artifact_guard(tmp_path):
    good = {"slope_g_per_kg": 60.0, "intercept_g": 5.0, "valid_range": {"weight_kg": [1, 4]},
            "trained_on": {"chickens": 25}, "metrics": {"grouped_cv": {"r2": 0.6}}}
    path = tmp_path / "oil.json"
    path.write_text(json.dumps(good))
    assert oil_estimator.load_model(str(path)) is not None
    path.write_text(json.dumps({**good, "trained_on": {"chickens": 3}}))
    assert oil_estimator.load_model(str(path)) is None and oil_estimator.last_problems()
    est = oil_estimator.estimate_oil(2.0, model=good)
    assert est["method"] == "regression" and est["estimated_oil_g"] == pytest.approx(125.0)
    assert oil_estimator.estimate_oil(2.0, model=None)["method"] in ("research_regression", "regression")  # never "assumption"


# ---- CSV row validation ----------------------------------------------------------------------

def test_row_validation_catches_unit_mistakes_and_impossible_oil():
    ok = research_data.parse_row({"actual_weight_kg": "2.4", "initial_fat_g": "500", "extracted_oil_g": "175",
                                  "camera_distance_cm": "100", "age_days": "42", "chicken_id": "bird-7"})
    assert ok["measured_weight_kg"] == 2.4 and ok["bird_tag"] == "bird-7" and ok["age_days"] == 42
    for bad in ({"actual_weight_kg": "2400"},                    # grams typed as kg
                {"actual_weight_kg": "-1"}, {"actual_weight_kg": "abc"},
                {"initial_fat_g": "100", "extracted_oil_g": "150"},
                {"initial_fat_g": "0"}):
        with pytest.raises(research_data.RowError):
            research_data.parse_row(bad)


# ---- fitting end-to-end (synthetic data, software test only) ---------------------------------

def _synthetic_weight_csv(path, birds=30):
    rng = np.random.default_rng(3)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["chicken_id", "actual_weight_kg", "body_length_cm", "body_width_cm", "camera_distance_cm",
                    "calibration_method"])
        for b in range(birds):
            length, width = rng.uniform(22, 38), rng.uniform(13, 24)
            weight = 0.0012 * length * width * rng.uniform(0.97, 1.03)
            for dist in (80, 100, 130):
                w.writerow([f"b{b}", round(weight, 3), round(length * rng.uniform(.98, 1.02), 2),
                            round(width, 2), dist, "marker"])
        w.writerow(["bad1", 2400, 30, 20, 100, "marker"])        # grams as kg  -> rejected
        w.writerow(["bad2", 2.0, 30, 20, 100, "none"])           # no marker    -> skipped
        w.writerow(["b0", round(0.0012 * 30 * 20, 3), 30, 20, 100, "marker"])


def test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped(tmp_path, capsys):
    from scripts import fit_weight_model as fw
    data, out = tmp_path / "d.csv", tmp_path / "weight_model.json"
    _synthetic_weight_csv(data)
    assert fw.main([str(data), "--out", str(out), "--dataset-version", "synthetic-test"]) == 0
    printed = capsys.readouterr().out
    assert "skipped" in printed and "grams entered as kg" in printed and "no calibration marker" in printed
    model = json.loads(out.read_text())
    assert model["feature_names"] == ["body_length_cm", "body_width_cm"] and model["dataset_version"] == "synthetic-test"
    assert model["metrics"]["grouped_cv"]["scanner_accuracy_score_pct"] > 0
    assert model["metrics"]["distance_consistency"]["birds"] == 30
    assert weight_model.load_model(str(out)) is not None          # the fitter's output passes the guard


def test_fitting_refuses_to_write_an_unsupported_artifact(tmp_path):
    from scripts import fit_weight_model as fw
    data, out = tmp_path / "noise.csv", tmp_path / "m.json"
    rng = np.random.default_rng(0)
    with open(data, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["chicken_id", "actual_weight_kg", "body_length_cm", "body_width_cm"])
        for b in range(30):        # weight unrelated to size: held-out R2 will not be above 0
            w.writerow([b, round(rng.uniform(1, 3), 2), round(rng.uniform(20, 40), 1), round(rng.uniform(12, 25), 1)])
    assert fw.main([str(data), "--out", str(out)]) == 3 and not out.exists()


def test_evaluation_script_reports_methods_and_distance_consistency(tmp_path, capsys):
    from scripts import evaluate_scanner as ev
    path = tmp_path / "e.csv"
    path.write_text("\n".join([
        "chicken_id,actual_weight_kg,ai_visual_weight_kg,regression_weight_kg,camera_distance_cm",
        "a,2.0,2.5,2.1,80", "a,2.0,1.6,2.0,140", "b,3.0,3.3,3.0,90", "b,3.0,2.4,3.1,150"]))
    assert ev.main([str(path)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["methods"]["regression_weight_kg"]["mape_pct"] < out["methods"]["ai_visual_weight_kg"]["mape_pct"]
    assert out["distance_consistency"]["ai_visual_weight_kg"]["mean_cv_pct"] > \
        out["distance_consistency"]["regression_weight_kg"]["mean_cv_pct"]
    empty = tmp_path / "x.csv"
    empty.write_text("chicken_id,actual_weight_kg\na,2.0\n")
    assert ev.main([str(empty)]) == 2


# ---- export / import against the database ----------------------------------------------------

def test_export_import_round_trip_validates_ownership_duplicates_and_pairs(tmp_path, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from database.base import Base
    from models.detected_chicken import DetectedChicken
    from models.farm import Farm
    from models.scan_session import ScanSession, ScanType
    from models.user import User  # noqa: F401
    import models.scan_photo, models.ai_prediction, models.chicken_image, models.scan_summary  # noqa: F401,E401

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all([Farm(id=1, user_id=1, farm_name="a", location="x", capacity=10),
                    Farm(id=2, user_id=2, farm_name="b", location="y", capacity=10)])
        db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
        db.add(ScanSession(id=2, farm_id=2, scan_type=ScanType.UPLOAD))
        db.add_all([DetectedChicken(id=1, scan_session_id=1, tracking_id=1, body_length_cm=30.0, body_width_cm=20.0,
                                    scale_px_per_cm=9.0, calibrated_weight_kg=2.0),
                    DetectedChicken(id=2, scan_session_id=1, tracking_id=2),
                    DetectedChicken(id=3, scan_session_id=2, tracking_id=1)])      # someone else's bird
        db.commit()

        exported = research_data.to_csv(research_data.export_rows(db, 1))
        rows = list(csv.DictReader(exported.splitlines()))
        assert [r["detected_chicken_id"] for r in rows] == ["1", "2"]            # only the user's own
        assert rows[0]["calibration_method"] == "marker" and rows[1]["calibration_method"] == "none"
        assert rows[0]["body_length_cm"] == "30.0"

        text = "\n".join([
            "detected_chicken_id,chicken_id,actual_weight_kg,initial_fat_g,extracted_oil_g,camera_distance_cm",
            "1,bird-A,2.45,500,175,100",
            "1,bird-A,2.50,500,175,100",        # duplicate id
            "2,bird-B,2400,,,",                 # unit mistake
            "3,bird-C,2.0,,,",                  # not the user's chicken
            "2,bird-B,1.9,100,150,",            # oil > fat
        ])
        result = research_data.import_csv(db, 1, text)
        assert result["applied"] == 1 and len(result["rejected"]) == 4
        assert {r["row"] for r in result["rejected"]} == {3, 4, 5, 6}
        saved = db.get(DetectedChicken, 1)
        assert float(saved.measured_weight_kg) == 2.45 and saved.bird_tag == "bird-A" and saved.camera_distance_cm == 100
        assert db.get(DetectedChicken, 2).measured_weight_kg is None and db.get(DetectedChicken, 3).measured_weight_kg is None
        again = list(csv.DictReader(research_data.to_csv(research_data.export_rows(db, 1)).splitlines()))
        assert again[0]["oil_yield_percent"] == "35.0" and again[0]["chicken_id"] == "bird-A"

        with pytest.raises(research_data.RowError):
            research_data.import_csv(db, 1, "foo,bar\n1,2\n")


def test_width_outside_trained_range_is_unavailable_not_extrapolated():
    from scan_cv.weight_model import predict_weight
    model = {"version": "t", "intercept": 0.0, "coef_log_length": 1.0, "coef_log_width": 1.0,
             "valid_range": {"length_cm": [10, 30], "width_cm": [5, 12]}}
    assert predict_weight({"body_length_cm": 20, "body_width_cm": 9}, model)["weight_kg"] is not None
    out = predict_weight({"body_length_cm": 20, "body_width_cm": 25}, model)
    assert out["weight_kg"] is None and out["reason"] == "OUTSIDE_TRAINED_RANGE"


def test_registry_lists_candidates_under_their_own_kind(tmp_path):
    import json
    import sys
    sys.path.insert(0, "scripts")
    from model_registry import listing
    (tmp_path / "candidates").mkdir()
    (tmp_path / "candidates" / "weight_model_a.json").write_text(json.dumps({"version": "a"}))
    (tmp_path / "candidates" / "oil_model_b.json").write_text(json.dumps({"version": "b"}))
    out = listing(str(tmp_path))
    assert out["weight"]["candidates"] == ["weight_model_a.json"]
    assert out["oil"]["candidates"] == ["oil_model_b.json"]
