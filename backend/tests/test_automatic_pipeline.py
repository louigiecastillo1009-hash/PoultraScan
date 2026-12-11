"""The automatic chain with configured models, using SYNTHETIC artifacts (software tests only).

No number here is an experimental result. The artifacts below only prove that, once a valid model
is configured, scans use it without any user action, that predictions stay separate from actual
weights, and that approval/rollback and fallbacks behave.
"""
import json

import cv2
import numpy as np
import pytest

from scan_cv import pipeline, weight_model
from services import oil_estimator
from test_scan_cv import marker_image
from test_scan_validation_integration import _det, _result, env, photo  # noqa: F401

WEIGHT_MODEL = {"version": "synthetic-test", "intercept": -5.5, "coef_log_length": 1.0, "coef_log_width": 1.0,
                "valid_range": {"length_cm": [15, 45]}, "trained_on": {"chickens": 30, "photos": 60},
                "metrics": {"grouped_cv": {"r2": 0.8, "mape_pct": 9.0, "mae_kg": 0.2}}}
OIL_MODEL = {"version": "synthetic-oil", "slope_g_per_kg": 60.0, "intercept_g": 5.0,
             "valid_range": {"weight_kg": [1.0, 4.0]}, "trained_on": {"chickens": 30},
             "metrics": {"grouped_cv": {"r2": 0.6, "mae": 10.0}}}
BOX = [{"x1": 400.0, "y1": 300.0, "x2": 700.0, "y2": 500.0, "confidence": 0.9}]


def jpeg(image):
    return cv2.imencode(".jpg", image)[1].tobytes()


def test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(monkeypatch):
    # the 300x200 px bird box is converted to cm using the marker in the same photo
    monkeypatch.setattr(pipeline, "detect", lambda *_: BOX)
    monkeypatch.setattr(weight_model, "load_model", lambda *a, **k: WEIGHT_MODEL)
    d = pipeline.analyze(jpeg(marker_image(side_px=100)), "single")["detections"][0]
    assert d["weight_eligibility"] == "ELIGIBLE" and d["weight"]["method"] == "calibrated_regression"
    length, width = d["features"]["body_length_cm"], d["features"]["body_width_cm"]
    assert length > width > 0 and 15 <= length <= 45          # physical cm from the marker, not raw pixels
    assert length != 300.0 and d["features"]["scale_method"] == "aruco_marker_plane"
    expected = float(np.exp(-5.5) * length * width)       # the model's own equation, evaluated independently
    assert d["weight"]["weight_kg"] == pytest.approx(expected, abs=0.01)


def test_without_a_model_the_scan_still_works_and_says_why(monkeypatch):
    monkeypatch.setattr(pipeline, "detect", lambda *_: BOX)
    monkeypatch.setattr(weight_model, "load_model", lambda *a, **k: None)
    d = pipeline.analyze(jpeg(marker_image(side_px=100)), "single")["detections"][0]
    assert d["valid"] is True and d["weight"]["weight_kg"] is None
    assert d["weight_eligibility"] == "MODEL_UNAVAILABLE" and d["weight"]["reason"] == "MODEL_NOT_TRAINED"


def test_without_a_marker_no_physical_size_is_invented(monkeypatch):
    plain = np.full((800, 1000, 3), 200, np.uint8)
    monkeypatch.setattr(pipeline, "detect", lambda *_: BOX)
    monkeypatch.setattr(weight_model, "load_model", lambda *a, **k: WEIGHT_MODEL)
    d = pipeline.analyze(jpeg(plain), "single")["detections"][0]
    assert d["features"]["body_length_cm"] is None and d["weight"]["weight_kg"] is None
    assert d["weight_eligibility"] == "CALIBRATION_UNAVAILABLE" and d["valid"] is True   # health still runs


def test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(env, monkeypatch):
    from models.detected_chicken import DetectedChicken
    from schemas.ai_prediction_schema import MeasurementSchema
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr(oil_estimator, "load_model", lambda *a, **k: OIL_MODEL)
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1, weight=2.0)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    chicken = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]

    assert chicken["weight_method"] == "calibrated_regression" and chicken["effective_weight"] == 2.0
    assert chicken["oil"]["method"] == "regression" and chicken["estimated_oil_g"] == pytest.approx(125.0)
    assert chicken["oil"]["validated"] is False and chicken["estimated_oil_ml"] is None   # grams, not a yield %

    monkeypatch.setattr(AIPredictionService, "require_owned_session", staticmethod(lambda *a: None))
    saved = AIPredictionService.save_measurements(db, chicken["detected_chicken_id"], 1,
                                                  MeasurementSchema(measured_weight_kg=2.5))
    assert saved["weight_source"] == "user" and saved["effective_weight"] == 2.5
    assert saved["estimated_oil_g"] == pytest.approx(155.0)                    # recalculated, no rescan
    assert saved["predicted_weight_kg"] == 2.0                                  # original prediction kept
    assert saved["weight_prediction_error"]["regression"]["percentage_error"] == 20.0   # |2.0-2.5|/2.5
    assert float(db.get(DetectedChicken, chicken["detected_chicken_id"]).calibrated_weight_kg) == 2.0


def test_percentage_error_helper_and_oil_yield_are_separate_quantities():
    from services.accuracy import weight_errors
    assert weight_errors(2.0, 2.2, 1.0) == {
        "regression": {"predicted_kg": 2.2, "absolute_error_kg": 0.2, "percentage_error": 10.0, "accuracy_score": 90.0},
        "ai_visual": {"predicted_kg": 1.0, "absolute_error_kg": 1.0, "percentage_error": 50.0, "accuracy_score": 50.0}}
    assert weight_errors(None, 2.2, 1.0) is None
    assert oil_estimator.oil_yield_percent(175, 500) == 35.0


# ---- approval, versioning, rollback -------------------------------------------------------------

def test_candidate_approval_archives_the_previous_model_and_rollback_restores_it(tmp_path):
    from scripts import model_registry as reg
    first, second = tmp_path / "c1.json", tmp_path / "c2.json"
    first.write_text(json.dumps({**WEIGHT_MODEL, "version": "v1"}))
    second.write_text(json.dumps({**WEIGHT_MODEL, "version": "v2"}))
    assert reg.approve("weight", str(first), str(tmp_path))["archived_previous"] is None
    out = reg.approve("weight", str(second), str(tmp_path))
    assert out["version"] == "v2" and out["archived_previous"]
    assert json.loads((tmp_path / "weight_model.json").read_text())["version"] == "v2"
    reg.rollback("weight", str(tmp_path))
    assert json.loads((tmp_path / "weight_model.json").read_text())["version"] == "v1"


def test_an_unsupported_candidate_cannot_be_approved(tmp_path):
    from scripts import model_registry as reg
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({**WEIGHT_MODEL, "trained_on": {"chickens": 4}}))
    with pytest.raises(SystemExit):
        reg.approve("weight", str(bad), str(tmp_path))
    assert not (tmp_path / "weight_model.json").exists()
