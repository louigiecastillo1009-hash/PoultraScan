"""Why weight/oil are unavailable, regression running when its requirements are met, honest health text."""
import pytest

from ai_fakes import raw_obs
from services import measurement_status as ms
from services.health_engine import screen_chicken
from services.oil_estimator import estimate_oil
from scan_cv.weight_model import predict_weight
from test_scan_validation_integration import _det, _result, env, photo  # noqa: F401


class Row:
    def __init__(self, eligibility="CALIBRATION_UNAVAILABLE", px=None):
        self.weight_eligibility, self.scale_px_per_cm = eligibility, px


# A tiny model written for these tests only (NOT scientific data): it proves the plumbing executes.
TEST_MODEL = {"version": "test-only", "intercept": -5.5, "coef_log_length": 1.0, "coef_log_width": 1.0,
              "valid_range": {"length_cm": [10, 60]}, "experimental": True}


def codes(status):
    return [r["code"] for r in status["reasons"]]


def test_without_a_model_and_without_a_marker_both_real_blockers_are_reported(monkeypatch):
    monkeypatch.setattr(ms, "load_model", lambda: None)
    status = ms.weight_status(Row(), None)
    assert status["available"] is False and codes(status) == ["MODEL_NOT_TRAINED", "CALIBRATION_REQUIRED"]
    assert all(r["message"] and r["action"] for r in status["reasons"])


def test_with_a_model_the_missing_marker_is_the_only_reason(monkeypatch):
    monkeypatch.setattr(ms, "load_model", lambda: TEST_MODEL)
    assert codes(ms.weight_status(Row(), None)) == ["CALIBRATION_REQUIRED"]


def test_model_and_marker_present_but_no_value_means_outside_trained_range(monkeypatch):
    monkeypatch.setattr(ms, "load_model", lambda: TEST_MODEL)
    assert codes(ms.weight_status(Row("MODEL_UNAVAILABLE", px=12.0), None)) == ["OUTSIDE_TRAINED_RANGE"]


def test_an_ineligible_detection_is_reported_as_such(monkeypatch):
    monkeypatch.setattr(ms, "load_model", lambda: None)
    assert codes(ms.weight_status(Row("INELIGIBLE"), None)) == ["DETECTION_NOT_READY"]


def test_an_available_weight_has_no_reasons():
    assert ms.weight_status(Row(), 2.1) == {"available": True, "reasons": []}


def test_oil_needs_a_weight_and_says_so():
    assert codes(ms.oil_status(None, estimate_oil(None))) == ["WEIGHT_UNAVAILABLE"]
    assert ms.oil_status(2.0, estimate_oil(2.0))["available"] is True


def test_regression_executes_when_its_documented_requirements_are_satisfied():
    out = predict_weight({"body_length_cm": 30.0, "body_width_cm": 20.0}, TEST_MODEL)
    assert out["weight_kg"] == pytest.approx(2.452, abs=0.01) and out["method"] == "calibrated_regression"
    assert predict_weight({"body_length_cm": 30.0, "body_width_cm": 20.0}, None)["reason"] == "MODEL_NOT_TRAINED"
    assert predict_weight({"body_length_cm": None, "body_width_cm": None}, TEST_MODEL)["reason"] == "CALIBRATION_REQUIRED"
    assert predict_weight({"body_length_cm": 90.0, "body_width_cm": 20.0}, TEST_MODEL)["reason"] == "OUTSIDE_TRAINED_RANGE"


def test_oil_yield_formula_is_untouched_and_distinct_from_estimates():
    from services.oil_estimator import oil_yield_percent
    assert oil_yield_percent(30, 120) == 25.0          # extracted oil / initial FAT weight x 100


# ---- health wording -----------------------------------------------------------------------

def test_a_nonspecific_sign_is_named_not_described_generically():
    out = screen_chicken(raw_obs([("feathers", "FEATHERS_RUFFLED", "OBSERVED")]))
    assert out["status"] == "POSSIBLE_VISIBLE_ABNORMALITIES"
    text = " ".join(out["reasons"]).lower()
    assert "ruffled" in text and "does not point to a specific problem" in text and out["possible_conditions"] == []


def test_no_observation_means_no_abnormality_warning_at_all():
    out = screen_chicken(raw_obs())
    assert out["status"] == "NO_VISIBLE_ABNORMALITIES"
    assert "abnormality was observed" not in " ".join(out["reasons"]).lower()


# ---- whole pipeline: sitting bird on a scale, no marker ------------------------------------

def test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(env, monkeypatch):
    from schemas.analysis_schema import ChickenObservation
    from schemas.ai_prediction_schema import MeasurementSchema
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr(ms, "load_model", lambda: None)
    monkeypatch.setenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "false")
    raw = raw_obs(hidden=("legs", "feet"))
    raw["scene"] = {"posture": "sitting", "on_scale": True, "scale_visible": True}
    raw["scale_reading"] = {"visible": True, "display_type": "digital", "legible": True, "value": 2.45, "unit": "kg"}
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens",
                        lambda crops: ([ChickenObservation.model_validate(raw) for _ in crops],
                                       {"requests": 1, "prompt_tokens": 0, "output_tokens": 0,
                                        "providers": ["mock"], "failed": False}))
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1)]))     # no weight
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    chicken = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]

    # No regression model and no AI guess, but a readable scale: the reading IS the weight, no confirmation needed.
    assert chicken["effective_weight"] == 2.45 and chicken["weight_source"] == "scale"
    assert chicken["weight_status"]["available"] is True and chicken["oil_status"]["available"] is True
    assert chicken["health_screening"]["scale_reading"]["suggested_weight_kg"] == 2.45
    assert chicken["screening_status"] == "NO_VISIBLE_ABNORMALITIES" and chicken["healthy"] is not False
    assert {"legs", "feet"} <= set(chicken["health_screening"]["not_assessed_regions"])

    monkeypatch.setattr(AIPredictionService, "require_owned_session", staticmethod(lambda *a: None))
    saved = AIPredictionService.save_measurements(db, chicken["detected_chicken_id"], 1,
                                                  MeasurementSchema(measured_weight_kg=2.45))
    assert saved["weight_source"] == "user" and saved["weight_status"]["available"] is True
    assert saved["oil_status"]["available"] is True and saved["effective_oil_ml"] is not None


def test_every_key_region_gets_a_meaningful_line_and_hidden_legs_are_not_assessed():
    raw = raw_obs([("eyes", "EYE_DISCHARGE", "OBSERVED")], hidden=("legs", "feet"))
    out = screen_chicken(raw)
    by = {r["region"]: r for r in out["region_findings"]}
    assert len(by) == 12 and all(r["text"] for r in by.values())
    assert by["eyes"]["status"] == "POSSIBLE_ABNORMALITY" and "discharge" in by["eyes"]["text"].lower()
    assert by["legs"]["status"] == "NOT_VISIBLE" and by["feet"]["status"] == "NOT_VISIBLE"
    assert out["assessment_scope"] == "PARTIAL"


def test_model_diagnostics_report_the_missing_weight_model_without_secrets(monkeypatch):
    monkeypatch.setattr(ms, "load_model", lambda: None)
    info = ms.model_diagnostics()
    assert info["weight_model"]["failure_code"] == "WEIGHT_MODEL_NOT_CONFIGURED"
    assert info["detector_file_present"] is True
    assert "key" not in str(info).lower().replace("keyword", "")
