"""The reported defect: a recognised scale reading (1.615 kg) was shown only as a suggestion while the AI guess
(1.5 kg) stayed the primary weight. The scale reading must win automatically; AI values never override it."""
import json
from types import SimpleNamespace

import pytest

from services.ai_prediction_service import AIPredictionService
from services.oil_estimator import estimate_oil
from services.scene_context import interpret_scale_display
from services.weight_selection import verified_scale
from services.weight_evidence import run_dual_vision


def chicken(**kw):
    base = dict(measured_weight_kg=None, measured_oil_ml=None, calibrated_weight_kg=None, scale_px_per_cm=None)
    base.update(kw)
    return SimpleNamespace(**base)


def digital(text, **extra):
    raw = {"scale_visible": True, "display_type": "digital", "weight_text": text, "weight_unit": "kg", **extra}
    return {"scale_reading": interpret_scale_display(raw, 1)}


def pred(ai_kg, screening=None):
    return SimpleNamespace(estimated_weight=ai_kg, estimated_oil_ml=None,
                           health_screening=json.dumps(screening) if screening else None)


@pytest.mark.parametrize("shown,ai", [("1.615", 1.5), ("1.468", 1.5), ("0.936", 1.2)])
def test_scale_reading_beats_ai_estimate_with_full_precision(shown, ai):
    out = AIPredictionService._effective_values(chicken(), pred(ai, digital(shown)))
    assert out["effective_weight"] == float(shown)                 # 1.615 is not rounded to 1.5
    assert out["weight_source"] == "scale" and out["weight_method"] == "scale_reading"
    assert out["weight_verified"] is True and out["weight_experimental"] is False
    assert out["ai_visual_weight_kg"] == ai                         # independent AI value kept for research only


def test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess():
    out = AIPredictionService._effective_values(chicken(), pred(1.5, digital("1.615")))
    assert out["effective_oil_ml"] == estimate_oil(1.615, 0.0)["estimated_oil_ml"]
    assert out["effective_oil_ml"] != estimate_oil(1.5, None)["estimated_oil_ml"]


def test_market_readiness_uses_the_scale_weight():
    r = AIPredictionService._readiness(1.615, True, None)
    assert r == AIPredictionService._readiness(
        AIPredictionService._effective_values(chicken(), pred(1.5, digital("1.615")))["effective_weight"], True, None)


def test_price_fields_are_never_taken_as_weight():
    shown = digital("1.468", unit_price_text="180", total_price_text="264.24")     # 1.468 x 180 = 264.24
    assert verified_scale(shown)["kg"] == 1.468 and verified_scale(shown)["verification"] == "price"
    assert verified_scale(digital("180", unit_price_text="180", total_price_text="264.24")) is None


def test_price_mismatch_is_not_selected():
    assert verified_scale(digital("1.468", unit_price_text="180", total_price_text="500.00")) is None


def test_analog_dial_selected_as_approximate():
    raw = {"scale_visible": True, "display_type": "analog", "needle_clear": True, "needle_reading_text": "2",
           "dial_unit": "kg", "dial_max_text": "10"}
    out = AIPredictionService._effective_values(chicken(), pred(1.5, {"scale_reading": interpret_scale_display(raw, 1)}))
    assert out["effective_weight"] == 2.0 and out["scale_evidence"]["approximate"] is True


def test_unreadable_scale_does_not_fabricate_and_falls_back_to_ai_estimate_label():
    shown = digital("1.6?5")
    assert verified_scale(shown) is None
    out = AIPredictionService._effective_values(chicken(), pred(1.5, shown))
    assert out["weight_method"] == "legacy_visual" and out["effective_weight"] == 1.5     # never invented from the glare


def test_no_scale_uses_approved_regression_then_ai():
    assert AIPredictionService._effective_values(chicken(calibrated_weight_kg=1.4), pred(1.5))["weight_method"] == "calibrated_regression"
    assert AIPredictionService._effective_values(chicken(), pred(1.5))["weight_method"] == "legacy_visual"


def test_regression_does_not_replace_a_scale_reading():
    out = AIPredictionService._effective_values(chicken(calibrated_weight_kg=1.4), pred(1.5, digital("1.615")))
    assert out["effective_weight"] == 1.615


def test_typed_weight_remains_the_explicit_override():
    out = AIPredictionService._effective_values(chicken(measured_weight_kg=1.7), pred(1.5, digital("1.615")))
    assert out["effective_weight"] == 1.7 and out["weight_source"] == "user"


def test_multiple_chickens_never_share_one_reading():
    raw = {"scale_visible": True, "display_type": "digital", "weight_text": "1.615", "weight_unit": "kg"}
    block = {"scale_reading": interpret_scale_display(raw, chickens_in_photo=3)}
    assert verified_scale(block) is None


def test_secondary_vision_failure_keeps_scale_and_does_not_claim_dual_verification():
    s = digital("1.615")
    s["dual_vision"] = {"status": "SECONDARY_UNAVAILABLE", "dual_verified": False}
    v = verified_scale(s)
    assert v["kg"] == 1.615 and v["dual_verified"] is False and v["verification"] == "single_read"


def test_secondary_agreement_is_reported_as_dual_verified():
    s = digital("1.615")
    s["dual_vision"] = {"status": "AGREE", "dual_verified": True}
    assert verified_scale(s)["dual_verified"] is True


def test_secondary_disagreement_withholds_the_reading(monkeypatch):
    from ai import dual_vision as dv
    s = digital("1.615")
    monkeypatch.setattr(dv, "enabled", lambda orch: True)
    monkeypatch.setattr(dv, "run_secondary", lambda *a, **k: {
        "status": "OK", "reason": None, "provider": "openrouter_vision", "model": "m",
        "evidence": dv.VisionEvidence(chicken_visible=True, scale_visible=True, scale_display="digital",
                                      scale_value=1.915, scale_unit="kg")})
    obs = {"chicken_visible": True, "scale_reading": {"visible": True, "display_type": "digital", "legible": True,
                                                       "value": 1.615, "unit": "kg"}}
    import ai.orchestrator as orch_mod
    monkeypatch.setattr(orch_mod, "get_orchestrator", lambda: SimpleNamespace(settings=None))
    monkeypatch.setattr(orch_mod, "ScanBudget", lambda *a, **k: None)
    run_dual_vision([s], [obs], [b"crop"])
    assert s["scale_reading"]["dual_vision_conflict"] is True and verified_scale(s) is None
    assert AIPredictionService._effective_values(chicken(), pred(1.5, s))["weight_method"] == "legacy_visual"
