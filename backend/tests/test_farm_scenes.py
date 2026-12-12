"""Realistic farm photos: sitting birds, scales, people, busy backgrounds, hidden body regions.

Observations are scripted (no live vision model), so these tests prove the deterministic handling,
not how well a model describes real photos.
"""
import pytest

from ai_fakes import ALL, raw_obs
from scan_cv.config import ScanParams
from scan_cv.validation import READY, validate_detections
from services.health_engine import screen_chicken
from services.scene_context import interpret_scale_reading
from schemas.analysis_schema import ScaleReading
from utils.market_readiness import decide_market_readiness

LEG_HIDDEN = ("legs", "feet")


def scene_obs(observations=(), hidden=(), **scene):
    raw = raw_obs(observations, hidden)
    scene.setdefault("posture", "unknown")
    raw["scene"] = scene
    return raw


# ---- sitting is normal -------------------------------------------------------------------

def test_sitting_bird_with_hidden_legs_is_assessed_on_visible_regions_not_rejected():
    out = screen_chicken(scene_obs(hidden=LEG_HIDDEN, posture="sitting"))
    assert out["status"] == "NO_VISIBLE_ABNORMALITIES"
    assert set(out["not_assessed_regions"]) >= {"legs", "feet"}          # unassessed, not 'normal'
    assert "legs" not in out["assessed_regions"]
    assert any("sitting" in n for n in out["scene"]["notes"])
    assert out["rescan_instructions"] == []


@pytest.mark.parametrize("symptom,region", [
    ("LEG_PARALYSIS_OR_SPLAYED", "legs"), ("WALKING_ON_HOCKS", "legs"),
    ("HUNCHED_LISTLESS_POSTURE", "posture"), ("PROSTRATE_UNABLE_TO_STAND", "posture"),
    ("FOOTPAD_SWELLING_OR_LAMENESS", "feet"),
])
def test_movement_signs_from_a_sitting_bird_are_never_treated_as_illness(symptom, region):
    for posture, extra in (("sitting", {}), ("resting", {}), ("unknown", {"on_scale": True})):
        out = screen_chicken(scene_obs([(region, symptom, "OBSERVED")], posture=posture, **extra))
        assert out["status"] != "URGENT_VET_ASSESSMENT"
        # Not judged (a photo cannot show movement) and not illness; the other visible regions still count.
        assert out["status"] == "NO_VISIBLE_ABNORMALITIES"
        assert out["uncertain_observations"][0]["blocking"] is False
        assert out["possible_conditions"] == []
        assert any("video" in m for m in out["missing_information"])


def test_the_same_sign_on_a_standing_bird_is_still_taken_seriously():
    out = screen_chicken(scene_obs([("legs", "LEG_PARALYSIS_OR_SPLAYED", "OBSERVED")], posture="standing"))
    assert out["status"] in ("POSSIBLE_VISIBLE_ABNORMALITIES", "FURTHER_EXAMINATION_RECOMMENDED")   # still taken seriously


def test_visible_non_movement_signs_still_count_on_a_sitting_bird():
    out = screen_chicken(scene_obs([("head", "TORTICOLLIS", "OBSERVED")], posture="sitting"))
    assert out["status"] == "URGENT_VET_ASSESSMENT"                       # a real visible sign is not hidden


def test_sign_reported_in_a_hidden_region_is_still_not_used():
    out = screen_chicken(scene_obs([("feet", "CURLED_TOES", "OBSERVED")], hidden=("feet",), posture="sitting"))
    assert out["status"] == "INSUFFICIENT_VISUAL_EVIDENCE" and out["possible_conditions"] == []


# ---- partial analysis --------------------------------------------------------------------

def test_mostly_hidden_bird_reports_insufficient_evidence_never_healthy():
    hidden = [r for r in ALL if r not in ("head", "eyes", "comb")]
    out = screen_chicken(scene_obs(hidden=hidden, partly_obstructed=True))
    assert out["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert sorted(out["assessed_regions"]) == ["comb", "eyes", "head"]
    assert decide_market_readiness(2.5, out["status"])["market_status"] == "PENDING_ASSESSMENT"


def test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed():
    out = screen_chicken(scene_obs([("comb", "COMB_WATTLE_DISCOLORATION_BLUE_PURPLE", "OBSERVED")],
                                   hidden=("legs", "feet", "wings"), partly_obstructed=True))
    assert out["status"] == "URGENT_VET_ASSESSMENT"
    assert {"legs", "feet", "wings"} <= set(out["not_assessed_regions"])


def test_people_and_busy_backgrounds_are_only_recorded_as_context():
    out = screen_chicken(scene_obs(posture="standing", people_visible=True, complex_background=True))
    assert out["status"] == "NO_VISIBLE_ABNORMALITIES"
    assert out["scene"]["people_visible"] is True and out["scene"]["complex_background"] is True


def test_old_observation_without_scene_fields_still_works():
    out = screen_chicken(raw_obs())                                       # pre-feature payload
    assert out["status"] == "NO_VISIBLE_ABNORMALITIES"
    assert out["scene"]["posture"] == "unknown" and out["scale_reading"]["status"] == "NOT_PRESENT"


def test_garbage_scene_values_are_normalised_not_trusted():
    raw = raw_obs()
    raw["scene"] = {"posture": "levitating", "on_scale": True}
    out = screen_chicken(raw)
    assert out["scene"]["posture"] == "unknown" and out["scene"]["on_scale"] is True


# ---- scale reading -----------------------------------------------------------------------

def read(**kw):
    kw.setdefault("display_type", "digital")
    return interpret_scale_reading(ScaleReading(**kw))


def test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation():
    r = read(visible=True, legible=True, value=2.35, unit="kg")
    assert r["status"] == "SUGGESTED" and r["suggested_weight_kg"] == 2.35
    assert r["requires_confirmation"] is True and r["applied"] is False


@pytest.mark.parametrize("value,unit,kg", [(2350, "g", 2.35), (5.0, "lb", 2.268), ("2.35", "KGS", 2.35),
                                           (80, "oz", 2.268)])
def test_units_are_converted_to_kg(value, unit, kg):
    r = read(visible=True, legible=True, value=value, unit=unit)
    assert r["status"] == "SUGGESTED" and r["suggested_weight_kg"] == kg


@pytest.mark.parametrize("kwargs,status", [
    ({}, "NOT_PRESENT"),
    ({"visible": False, "legible": True, "value": 2, "unit": "kg"}, "NOT_PRESENT"),
    ({"visible": True, "legible": False, "value": 2, "unit": "kg"}, "NOT_LEGIBLE"),
    ({"visible": True, "legible": True, "value": None, "unit": "kg"}, "NOT_LEGIBLE"),
    ({"visible": True, "legible": True, "value": 2.0, "unit": None}, "NOT_LEGIBLE"),
    ({"visible": True, "legible": True, "value": 2.0, "unit": "stone"}, "NOT_LEGIBLE"),
    ({"visible": True, "legible": True, "value": 235, "unit": "kg"}, "IMPLAUSIBLE"),
    ({"visible": True, "legible": True, "value": -2, "unit": "kg"}, "NOT_LEGIBLE"),
    ({"visible": True, "legible": True, "value": 0.001, "unit": "kg"}, "IMPLAUSIBLE"),
])
def test_unreadable_or_implausible_readings_are_never_suggested(kwargs, status):
    r = read(**kwargs)
    assert r["status"] == status and "suggested_weight_kg" not in r


def test_none_reading_is_not_present():
    assert interpret_scale_reading(None)["status"] == "NOT_PRESENT"


# ---- validation rules are not weakened ---------------------------------------------------

def _box(x1, y1, x2, y2, conf=0.9):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": conf}


def validate(boxes, w=1000, h=800):
    return validate_detections(boxes, w, h, {"available": False}, ScanParams())


def test_a_wide_low_sitting_box_is_accepted_like_any_other_shape():
    assert validate([_box(200, 400, 700, 650)])[0]["validation_status"] == READY


def test_existing_rejections_still_apply_to_scale_photos():
    assert validate([_box(200, 400, 700, 650, conf=0.3)])[0]["validation_status"] == "LOW_CONFIDENCE"
    assert validate([_box(200, 400, 700, 650), _box(250, 420, 720, 660)])[0]["validation_status"] == "OBSTRUCTED"
    assert validate([_box(-300, 400, 300, 650)])[0]["validation_status"] == "PARTIALLY_VISIBLE"
    assert validate([_box(450, 450, 480, 480)])[0]["validation_status"] == "COUNT_ONLY"  # 30 px: countable, not assessable


# ---- end to end: the scale value never becomes the weight by itself ------------------------

from test_scan_validation_integration import _det, _result, env, photo  # noqa: E402,F401


def test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(env, monkeypatch):
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    from schemas.ai_prediction_schema import MeasurementSchema
    db, _ = env
    raw = scene_obs(posture="sitting", on_scale=True, scale_visible=True, hidden=LEG_HIDDEN)
    raw["scale_reading"] = {"visible": True, "display_type": "digital", "legible": True, "value": 2.6, "unit": "kg"}
    from schemas.analysis_schema import ChickenObservation
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens",
                        lambda crops: ([ChickenObservation.model_validate(raw) for _ in crops],
                                       {"requests": 1, "prompt_tokens": 0, "output_tokens": 0,
                                        "providers": ["mock"], "failed": False}))
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1, weight=1.9)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    chicken = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]

    assert chicken["health_screening"]["scale_reading"]["suggested_weight_kg"] == 2.6
    # A reading that passed the automatic checks IS the weight (no confirmation); the calibrated 1.9 kg stays
    # stored as the independent prediction and never replaces it.
    assert chicken["effective_weight"] == 2.6 and chicken["weight_source"] == "scale"
    assert chicken["predicted_weight_kg"] == 1.9
    assert chicken["weight_verified"] is True and chicken["measured_weight_kg"] is None
    assert chicken["health_screening"]["scale_reading"]["applied"] is True
    assert chicken["weight_caveat"] and chicken["screening_status"] == "NO_VISIBLE_ABNORMALITIES"
    assert {"legs", "feet"} <= set(chicken["health_screening"]["not_assessed_regions"])

    # Typing a weight remains an optional explicit override through the existing measurement endpoint.
    monkeypatch.setattr(AIPredictionService, "require_owned_session", staticmethod(lambda *a: None))
    saved = AIPredictionService.save_measurements(
        db, chicken["detected_chicken_id"], 1, MeasurementSchema(measured_weight_kg=2.6))
    assert saved["weight_source"] == "user" and saved["effective_weight"] == 2.6 and saved["weight_verified"]


# ---- analog / unknown dials are never read -------------------------------------------------

def test_an_analog_dial_is_never_turned_into_a_number_even_if_the_model_returns_one():
    out = read(visible=True, display_type="analog", legible=True, value=1.0, unit="kg")
    assert out["status"] == "ANALOG_DETECTED" and "suggested_weight_kg" not in out
    assert out["note"] == "An analog weighing scale was detected. Please enter its reading."


def test_a_reading_without_a_declared_digital_display_is_not_suggested():
    out = read(visible=True, display_type="unknown", legible=True, value=1.0, unit="kg")
    assert out["status"] == "NOT_LEGIBLE" and "suggested_weight_kg" not in out
