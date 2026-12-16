"""Screening engine + verification rules + observation parsing."""
import json

import pytest

from schemas.analysis_schema import ChickenObservation
from services.health_engine import screen_chicken, summarize_screening
from utils.health_observation import _parse, build_prompt

ALL = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]


def obs(observations=(), hidden=(), visible=True, usable=True, blurry=False):
    return {
        "chicken_visible": visible,
        "image_quality": {"usable": usable, "blurry": blurry},
        "regions": {r: ("NOT_VISIBLE" if r in hidden else "VISIBLE") for r in ALL},
        "observations": [
            {"region": r, "symptom": s, "status": st, "evidence": "seen"} for r, s, st in observations
        ],
    }


def status(**kw):
    reported = kw.pop("reported", None)
    return screen_chicken(obs(**kw), reported)["status"]


def test_clean_chicken_with_enough_regions_has_no_visible_abnormalities():
    r = screen_chicken(obs())
    assert r["status"] == "NO_VISIBLE_ABNORMALITIES"
    assert r["status_label"] == "No visible health issues detected"
    assert r["diagnosis_confirmed"] is False and "veterinary" in r["disclaimer"].lower()
    assert r["possible_conditions"] == []


def test_hidden_regions_are_never_classified_healthy():
    hidden = [r for r in ALL if r not in ("eyes", "comb", "feathers")]  # only 3 visible
    r = screen_chicken(obs(hidden=hidden))
    assert r["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert "wattles" in r["not_assessed_regions"]
    assert any("not clearly visible" in m for m in r["missing_information"])


def test_poor_image_or_no_chicken_requires_rescan_with_instructions():
    for kw in ({"usable": False}, {"blurry": True}, {"visible": False}):
        r = screen_chicken(obs(**kw))
        assert r["status"] == "RESCAN_REQUIRED" and r["rescan_instructions"]


def test_uncertain_observation_is_not_a_confirmed_symptom():
    r = screen_chicken(obs([("eyes", "EYE_SWOLLEN_OR_CLOSED", "UNCERTAIN")]))
    assert r["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert r["possible_conditions"] == [] and len(r["uncertain_observations"]) == 1


def test_single_nonspecific_sign_is_possible_abnormality_without_conditions():
    r = screen_chicken(obs([("feathers", "FEATHERS_RUFFLED", "OBSERVED")]))
    assert r["status"] == "POSSIBLE_VISIBLE_ABNORMALITIES" and r["possible_conditions"] == []


def test_suggestive_sign_recommends_further_examination_with_references():
    r = screen_chicken(obs([("feet", "CURLED_TOES", "OBSERVED")]))
    assert r["status"] == "FURTHER_EXAMINATION_RECOMMENDED"
    assert r["possible_conditions"][0]["references"]
    assert r["diagnosis_confirmed"] is False


def test_urgent_signs_escalate_independently_of_the_model():
    assert status(observations=[("comb", "COMB_WATTLE_DISCOLORATION_BLUE_PURPLE", "OBSERVED")]) == "URGENT_VET_ASSESSMENT"
    assert status(observations=[("head", "TORTICOLLIS", "OBSERVED")]) == "URGENT_VET_ASSESSMENT"
    combo = [("head", "FACE_OR_HEAD_SWELLING", "OBSERVED"), ("wattles", "COMB_WATTLE_SWELLING", "OBSERVED")]
    assert status(observations=combo) == "URGENT_VET_ASSESSMENT"


def test_farmer_reported_signs_are_separate_and_can_escalate():
    r = screen_chicken(obs(), ["SUDDEN_DEATHS", "not_a_real_id"])
    assert r["status"] == "URGENT_VET_ASSESSMENT"
    assert r["farmer_reported"] == [
        {"id": "SUDDEN_DEATHS", "label": "Sudden deaths in the flock", "source": "farmer_reported"}]
    assert all(o["source"] == "ai_observed" for o in r["observations"])
    # reported signs never create an AI observation or a condition association
    quiet = screen_chicken(obs(), ["DIARRHEA"])
    assert quiet["status"] == "NO_VISIBLE_ABNORMALITIES" and quiet["possible_conditions"] == []


def test_contradictions_are_downgraded_not_trusted():
    # sign reported in a region the model itself marked not visible
    r = screen_chicken(obs([("comb", "COMB_WATTLE_NECROSIS_OR_DARK_SCABS", "OBSERVED")], hidden=["comb"]))
    assert r["status"] != "URGENT_VET_ASSESSMENT" and r["contradictions"]
    # same sign both present and absent
    r = screen_chicken(obs([("eyes", "EYE_DISCHARGE", "OBSERVED"), ("eyes", "EYE_DISCHARGE", "NOT_OBSERVED")]))
    assert r["contradictions"] and r["status"] != "POSSIBLE_VISIBLE_ABNORMALITIES"
    # sign in a region where it cannot occur
    r = screen_chicken(obs([("legs", "EYE_DISCHARGE", "OBSERVED")]))
    assert r["contradictions"] and r["possible_conditions"] == []


def test_unknown_terms_and_fuzzy_matches_are_not_used_as_evidence():
    r = screen_chicken(obs([("eyes", "glowing green aura", "OBSERVED")]))
    # An unrecognised term is listed but not used, and it does not erase the regions that were assessed.
    assert r["status"] == "NO_VISIBLE_ABNORMALITIES" and r["uncertain_observations"] and r["possible_conditions"] == []
    r = screen_chicken(obs([("head", "swolen wattels", "OBSERVED")]))
    assert r["possible_conditions"] == [] and r["status"] != "URGENT_VET_ASSESSMENT"


def test_no_numeric_confidence_or_probability_anywhere_in_output():
    r = screen_chicken(obs([("feet", "CURLED_TOES", "OBSERVED")]))
    text = json.dumps(r).lower()
    assert "probab" not in text and "% " not in text and "accuracy" not in text
    assert "confidence" not in r


def test_invalid_or_missing_model_output_is_rescan_never_healthy():
    assert screen_chicken(None)["status"] == "RESCAN_REQUIRED"
    assert screen_chicken({"regions": "garbage", "observations": [{"region": 1}]})["status"] == "RESCAN_REQUIRED"
    assert screen_chicken(None)["provider_unavailable"] is True


def test_summary_is_deterministic_text():
    r = screen_chicken(obs([("feet", "CURLED_TOES", "OBSERVED")]))
    assert summarize_screening(r) == summarize_screening(r)
    assert "not a diagnosis" in summarize_screening(r).lower()


# ---- observation parsing (Gemini JSON validation) ---------------------------

def good_item(n):
    return {"image_id": f"image_{n}", "chicken_visible": True, "regions": {"eyes": "VISIBLE"},
            "observations": [], "disease": "AVIAN_INFLUENZA", "weight_kg": 9}


def test_parse_discards_fields_the_model_must_not_supply():
    out = _parse(json.dumps([good_item(1)]), 1)[0]
    assert isinstance(out, ChickenObservation)
    dumped = out.model_dump()
    assert "disease" not in dumped and "weight_kg" not in dumped


def test_parse_rejects_bad_json_wrong_count_and_bad_ids():
    with pytest.raises(ValueError):
        _parse("not json", 1)
    with pytest.raises(ValueError):
        _parse(json.dumps([good_item(1)]), 2)
    bad = good_item(1)
    bad["image_id"] = "image_9"
    with pytest.raises(ValueError):
        _parse(json.dumps([bad]), 1)


def test_one_invalid_item_only_affects_that_chicken():
    broken = {"image_id": "image_2", "regions": {}, "observations": [{"region": "eyes", "status": "MAYBE"}]}
    out = _parse(json.dumps([good_item(1), broken]), 2)
    assert isinstance(out[0], ChickenObservation) and out[1] is None


def test_prompt_is_bounded_and_forbids_diagnosis_and_numbers():
    prompt = build_prompt(4)
    assert len(prompt) < 7700  # whole prompt, including the 33-sign vocabulary (7,000 before the evidence-qualifier guidance)
    assert "Do NOT name diseases" in prompt and "weights" in prompt
    assert "AVIAN_INFLUENZA" not in prompt  # the disease knowledge stays local
