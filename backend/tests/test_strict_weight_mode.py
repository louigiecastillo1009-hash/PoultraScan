from types import SimpleNamespace

from services.ai_prediction_service import AIPredictionService


def chicken(**kw):
    base = dict(measured_weight_kg=None, measured_oil_ml=None, calibrated_weight_kg=None, scale_px_per_cm=None)
    base.update(kw)
    return SimpleNamespace(**base)


def pred(w):
    return SimpleNamespace(estimated_weight=w, estimated_oil_ml=None)


def test_default_keeps_ai_estimate_as_labelled_experimental(monkeypatch):
    monkeypatch.delenv("EXPERIMENTAL_AI_WEIGHT_ENABLED", raising=False)
    out = AIPredictionService._effective_values(chicken(), pred(1.5))
    assert out["effective_weight"] == 1.5 and out["weight_method"] == "legacy_visual" and out["weight_experimental"]


def test_strict_mode_reports_weight_unavailable_not_an_ai_guess(monkeypatch):
    monkeypatch.setenv("EXPERIMENTAL_AI_WEIGHT_ENABLED", "false")
    out = AIPredictionService._effective_values(chicken(), pred(1.5))
    assert out["effective_weight"] is None and out["weight_method"] is None
    assert out["ai_visual_weight_kg"] == 1.5          # still recorded for research, never shown as the weight


def test_strict_mode_does_not_affect_measured_or_regression_weights(monkeypatch):
    monkeypatch.setenv("EXPERIMENTAL_AI_WEIGHT_ENABLED", "false")
    assert AIPredictionService._effective_values(chicken(measured_weight_kg=1.695), pred(1.5))["effective_weight"] == 1.695
    out = AIPredictionService._effective_values(chicken(calibrated_weight_kg=1.4), pred(1.5))
    assert out["effective_weight"] == 1.4 and out["weight_method"] == "calibrated_regression"
