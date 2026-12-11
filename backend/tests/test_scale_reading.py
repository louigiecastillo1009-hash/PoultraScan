"""Whole-photo scale display: text transcription in, deterministic decision out."""
import pytest

from services.accuracy import weight_errors
from services.scene_context import interpret_scale_display as interpret
from utils import scale_reader as sr


def raw(**kw):
    base = dict(scale_visible=True, display_type="digital", weight_text="1.695", weight_unit="kg",
                unit_price_text="140.00", total_price_text="237.30", capacity_text=None)
    base.update(kw)
    return base


def test_weight_unit_price_and_total_price_are_told_apart_and_decimals_kept():
    out = interpret(raw())
    assert out["status"] == "SUGGESTED" and out["suggested_weight_kg"] == 1.695
    assert out["price_check"] is True and out["requires_confirmation"] is True and out["applied"] is False


@pytest.mark.parametrize("text,unit,kg", [("1695", "g", 1.695), ("1.695", "kg", 1.695), ("1,695", "kg", 1.695),
                                           ("2.5", "KG", 2.5), ("3.75", "lb", 1.701)])
def test_units_are_normalised_to_kilograms(text, unit, kg):
    assert interpret(raw(weight_text=text, weight_unit=unit, unit_price_text=None, total_price_text=None)
                     )["suggested_weight_kg"] == pytest.approx(kg, abs=0.001)


def analog(**kw):
    base = dict(scale_visible=True, display_type="analog", weight_text=None, weight_unit=None,
                needle_reading_text="2", dial_unit="kg", dial_max_text="5", needle_clear=True)
    base.update(kw)
    return base


def test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion():
    out = interpret(analog())
    assert out["status"] == "SUGGESTED" and out["suggested_weight_kg"] == 2.0
    assert out["approximate"] is True and out["requires_confirmation"] is True and out["applied"] is False


@pytest.mark.parametrize("kw", [dict(needle_clear=False), dict(needle_reading_text=None), dict(dial_unit=None),
                                dict(needle_reading_text="5"), dict(needle_reading_text="7"),
                                dict(needle_reading_text="0")])
def test_an_unclear_or_capacity_confusing_dial_asks_the_user_instead_of_guessing(kw):
    out = interpret(analog(**kw))
    assert out["status"] == "ANALOG_DETECTED" and "suggested_weight_kg" not in out
    assert out["note"] == "Couldn't read the scale clearly. Enter the weight."


def test_analog_reading_in_grams_and_with_several_chickens():
    assert interpret(analog(needle_reading_text="1500", dial_unit="g", dial_max_text="5000"))["suggested_weight_kg"] == 1.5
    assert interpret(analog(), chickens_in_photo=2)["status"] == "MULTIPLE_CHICKENS"


def test_a_price_read_as_the_weight_is_rejected_not_used():
    assert interpret(raw(weight_text="140.00"))["status"] == "AMBIGUOUS"
    assert interpret(raw(weight_text="237.30"))["status"] == "AMBIGUOUS"


def test_prices_that_do_not_agree_with_the_weight_mean_the_reading_is_not_trusted():
    assert interpret(raw(total_price_text="199.00"))["status"] == "AMBIGUOUS"
    assert interpret(raw(weight_text="1.7"))["status"] == "AMBIGUOUS"


def test_capacity_is_not_a_reading():
    assert interpret(raw(weight_text="30", weight_unit="kg", unit_price_text=None, total_price_text=None,
                         capacity_text="Max 30 kg"))["status"] == "AMBIGUOUS"


@pytest.mark.parametrize("text", [None, "", "1.6?5", "1.69_", "1.6.9", "abc", "--"])
def test_unclear_digits_are_never_repaired(text):
    assert interpret(raw(weight_text=text))["status"] == "NOT_LEGIBLE"


def test_unit_must_be_visible_and_analog_is_never_read():
    assert interpret(raw(weight_unit=None))["status"] == "NOT_LEGIBLE"
    analog = interpret(raw(display_type="analog", weight_text="1.7"))
    assert analog["status"] == "ANALOG_DETECTED" and "suggested_weight_kg" not in analog


def test_no_scale_means_nothing_is_required():
    out = interpret(raw(scale_visible=False))
    assert out["status"] == "NOT_PRESENT" and out["requires_confirmation"] is False
    assert interpret(None)["status"] == "NOT_PRESENT"


def test_implausible_values_are_not_suggested():
    assert interpret(raw(weight_text="45", unit_price_text=None, total_price_text=None))["status"] == "IMPLAUSIBLE"


def test_one_reading_is_never_given_to_every_chicken_in_a_flock_photo():
    out = interpret(raw(), chickens_in_photo=3)
    assert out["status"] == "MULTIPLE_CHICKENS" and "suggested_weight_kg" not in out


def test_parse_handles_fences_and_garbage():
    text = '```json\n{"scale_visible": true, "display_type": "Digital", "weight_text": "1.695", "weight_unit": "kg"}\n```'
    assert sr.parse(text)["weight_text"] == "1.695" and sr.parse(text)["display_type"] == "digital"
    assert sr.parse("nope") is None and sr.parse('{"x": 1}') is None


def test_one_request_per_photo_cached_and_failures_not_cached(monkeypatch):
    import utils.chicken_verifier as cv
    sr._cache.clear()
    sr._limiter.reset()
    answers = iter([None, {"scale_visible": False}])
    calls = []
    monkeypatch.setattr(cv, "_ask_models", lambda b, prompt=None, parse=None: (calls.append(prompt), next(answers))[1])
    monkeypatch.setattr(sr, "_shrink", lambda b: b)
    assert sr.read_scale(b"p") is None
    assert sr.read_scale(b"p") == {"scale_visible": False}
    assert sr.read_scale(b"p") == {"scale_visible": False}
    assert len(calls) == 2 and calls[0] == sr.PROMPT
    sr._cache.clear()


def test_research_error_and_score_match_the_defined_formula():
    out = weight_errors(1.695, None, 1.5)["ai_visual"]
    assert out["absolute_error_kg"] == 0.195
    assert out["percentage_error"] == pytest.approx(11.50, abs=0.005)
    assert out["accuracy_score"] == pytest.approx(88.50, abs=0.005)


# ---- wiring into the scan ----------------------------------------------------------------------
class Chick:
    def __init__(self, photo=1, measured=None):
        self.scan_photo_id, self.measured_weight_kg = photo, measured


def _attach(monkeypatch, chickens, screenings, reading, photos=None):
    from services.ai_prediction_service import AIPredictionService
    calls = []
    monkeypatch.setattr(sr, "read_scale", lambda b: (calls.append(b), reading)[1])
    usage = AIPredictionService._attach_scale_readings(screenings, chickens, photos or {1: b"photo"})
    return usage, calls


def test_single_chicken_gets_a_suggestion_and_the_copied_visual_estimate_is_dropped(monkeypatch):
    screenings = [{"visual_weight_kg": 1.695}]
    usage, calls = _attach(monkeypatch, [Chick()], screenings, raw())
    assert screenings[0]["scale_reading"]["suggested_weight_kg"] == 1.695
    assert screenings[0]["visual_weight_kg"] is None            # indistinguishable from reading the display
    assert usage == {"requests": 1, "photos": 1} and len(calls) == 1


def test_an_independent_visual_estimate_is_kept_untouched(monkeypatch):
    screenings = [{"visual_weight_kg": 1.5}]
    _attach(monkeypatch, [Chick()], screenings, raw())
    assert screenings[0]["visual_weight_kg"] == 1.5
    assert weight_errors(1.695, None, screenings[0]["visual_weight_kg"])["ai_visual"]["percentage_error"] == 11.5


def test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(monkeypatch):
    screenings = [{}, {}, {}]
    usage, calls = _attach(monkeypatch, [Chick(), Chick(), Chick()], screenings, raw())
    assert len(calls) == 1 and usage["requests"] == 1
    assert all(s["scale_reading"]["status"] == "MULTIPLE_CHICKENS" and "suggested_weight_kg" not in s["scale_reading"]
               for s in screenings)


def test_no_request_when_the_user_already_confirmed_the_weight(monkeypatch):
    usage, calls = _attach(monkeypatch, [Chick(measured=1.7)], [{}], raw())
    assert not calls and usage["requests"] == 0


def test_provider_failure_leaves_the_scan_unchanged(monkeypatch):
    screenings = [{"scale_reading": {"status": "NOT_PRESENT"}, "visual_weight_kg": 1.4}]
    usage, _ = _attach(monkeypatch, [Chick()], screenings, None)
    assert screenings[0]["scale_reading"] == {"status": "NOT_PRESENT"} and usage["requests"] == 0


def test_it_can_be_switched_off(monkeypatch):
    monkeypatch.setenv("SCAN_SCALE_READING", "false")
    usage, calls = _attach(monkeypatch, [Chick()], [{}], raw())
    assert not calls and usage["photos"] == 0


def test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved():
    from services.ai_prediction_service import AIPredictionService
    chicken = type("C", (), {"measured_weight_kg": 1.695, "measured_oil_ml": None, "calibrated_weight_kg": None,
                             "validation_status": None})()
    prediction = type("P", (), {"estimated_weight": 1.5, "estimated_oil_ml": None})()
    out = AIPredictionService._effective_values(chicken, prediction)
    assert out["effective_weight"] == 1.695 and out["weight_source"] == "user" and out["weight_verified"] is True
    assert out["ai_visual_weight_kg"] == 1.5
    assert out["weight_prediction_error"]["ai_visual"]["accuracy_score"] == pytest.approx(88.5, abs=0.01)
    assert out["effective_oil_ml"] is not None            # oil recalculated from the confirmed weight, no rescan
