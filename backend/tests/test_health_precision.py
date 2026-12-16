"""Health precision: fewer false "Not Healthy" results WITHOUT losing the ability to flag a visibly unhealthy chicken.

Synthetic observations and scripted providers only (no photo, no live request). It shows how the RULES treat structured evidence;
it says nothing about real-world disease-detection accuracy.
"""
import json

import pytest

from ai.agents import ReviewItem, review_screenings
from ai_fakes import Fake, make_orch, verdicts
from schemas.analysis_schema import ChickenObservation, Observation
from services import health_consistency as hc
from services.health_engine import screen_chicken
from services.knowledge_loader import load_knowledge
from utils.market_readiness import decide_market_readiness

ALL = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]
KB = load_knowledge()


def sign(region, symptom, status="OBSERVED", evidence="seen", **qualifiers):
    return {"region": region, "symptom": symptom, "status": status, "evidence": evidence, **qualifiers}


def bird(*signs, hidden=(), posture="standing"):
    return {"chicken_visible": True, "image_quality": {"usable": True, "blurry": False},
            "regions": {r: ("NOT_VISIBLE" if r in hidden else "VISIBLE") for r in ALL},
            "scene": {"posture": posture}, "observations": list(signs)}


def status(raw):
    return screen_chicken(raw)["health_status"]


RUFFLED = ("feathers", "FEATHERS_RUFFLED")
FEATHER_LOSS = ("feathers", "FEATHER_LOSS_OR_DAMAGE")
WOUND = ("skin", "SKIN_WOUNDS_OR_BLEEDING")
EYE_SWOLLEN = ("eyes", "EYE_SWOLLEN_OR_CLOSED")


# ------------------------------------------------------------------ the qualifiers are optional, lenient and cannot break a scan
def test_a_garbled_qualifier_is_ignored_never_a_validation_failure():
    o = Observation.model_validate(sign("skin", "SKIN_WOUNDS_OR_BLEEDING", clearly_visible="maybe", on_target=7, normal_cause="lol"))
    assert (o.clearly_visible, o.on_target, o.normal_cause) == (None, None, None)
    assert Observation.model_validate(sign("skin", "x", clearly_visible="false", normal_cause="Normal Feathers")).clearly_visible is False
    assert Observation.model_validate(sign("skin", "x", normal_cause="none")).normal_cause is None
    ChickenObservation.model_validate(bird(sign(*WOUND, normal_cause=["not", "a", "string"])))     # the whole answer still parses


def test_answers_without_qualifiers_behave_exactly_as_before():
    """Older answers and every stored scan carry no qualifiers: nothing about them may change."""
    assert status(bird(sign(*WOUND))) == "NOT_HEALTHY"
    assert status(bird(sign(*RUFFLED))) == "NOT_HEALTHY"           # no doubt was expressed, so the sign still counts
    assert status(bird()) == "HEALTHY"


# ------------------------------------------------------------------ false positives: ordinary appearance is not an abnormality
@pytest.mark.parametrize("name,symptom,cause", [
    ("ruffled feathers of a resting bird", RUFFLED, "resting_posture"),
    ("dirt on the feathers", ("feathers", "SOILED_VENT_FEATHERS"), "dirt"),
    ("pale comb under a colour cast", ("comb", "COMB_WATTLE_PALE"), "lighting"),
    ("hunched look of a resting bird", ("posture", "HUNCHED_LISTLESS_POSTURE"), "resting_posture"),
])
def test_an_easily_mistaken_sign_with_a_named_ordinary_cause_is_set_aside_as_normal(name, symptom, cause):
    r = screen_chicken(bird(sign(*symptom, normal_cause=cause)))
    assert r["health_status"] == "HEALTHY", name
    assert r["visible_abnormalities"] == [] and len(r["normal_variations"]) == 1
    assert r["set_aside_observations"][0]["reason"] == "normal_variation"      # recorded, never silently dropped


@pytest.mark.parametrize("name,symptom,cause", [
    ("uneven feathers", FEATHER_LOSS, "normal_feathers"),
    ("a reflection on the eye", ("eyes", "EYE_DISCHARGE"), "reflection"),
    ("natural pink skin between feathers", ("skin", "SKIN_DERMATITIS_OR_SCALING"), "normal_skin"),
])
def test_signs_that_can_also_be_real_injuries_need_a_confirming_second_look_before_they_count_as_normal(name, symptom, cause):
    one_look = screen_chicken(bird(sign(*symptom, normal_cause=cause)))
    assert one_look["health_status"] == "INSUFFICIENT_EVIDENCE" and one_look["normal_variations"] == [], name   # not cleared on one look
    two_looks = screen_chicken(bird(sign(*symptom, normal_cause=cause)), second_look=True)
    assert two_looks["health_status"] == "HEALTHY" and len(two_looks["normal_variations"]) == 1, name
    still_there = screen_chicken(bird(sign(*symptom, clearly_visible=True)), second_look=True)         # no cause named: a finding
    assert still_there["health_status"] == "NOT_HEALTHY", name


def test_a_faint_easily_mistaken_sign_is_not_a_finding_and_not_healthy_either_it_is_rechecked():
    r = screen_chicken(bird(sign(*RUFFLED, clearly_visible=False)))
    assert r["health_status"] == "INSUFFICIENT_EVIDENCE" and r["visible_abnormalities"] == []     # neither accused nor cleared
    assert r["uncertain_signs"]                                                                   # and it says why


def test_a_sign_on_another_bird_or_the_background_says_nothing_about_this_chicken():
    r = screen_chicken(bird(sign(*WOUND, on_target=False), sign(*EYE_SWOLLEN, normal_cause="other_bird")))
    assert r["health_status"] == "HEALTHY" and r["photographic_artifacts"] and r["visible_abnormalities"] == []


def test_posture_alone_is_not_distress_a_resting_bird_is_not_flagged_for_what_one_photo_cannot_show():
    assert status(bird(sign("posture", "HUNCHED_LISTLESS_POSTURE"), posture="resting")) == "HEALTHY"
    assert status(bird(sign("legs", "LEG_PARALYSIS_OR_SPLAYED"), posture="sitting")) == "HEALTHY"
    assert status(bird(sign("head", "TORTICOLLIS", evidence="head turned down", normal_cause="resting_posture"))) == "INSUFFICIENT_EVIDENCE"


# ------------------------------------------------------------------ false negatives: a visible injury is never explained away
@pytest.mark.parametrize("name,symptom", [
    ("open wound", WOUND), ("swollen eye", EYE_SWOLLEN), ("marked swelling", ("head", "FACE_OR_HEAD_SWELLING")),
    ("severe feather damage", FEATHER_LOSS), ("scabs", ("skin", "SKIN_CRUSTING_OR_SCABBING")),
    ("deformed leg", ("legs", "LEG_BOWING_OR_DEFORMITY")), ("wing droop", ("wings", "WING_DROOP_OR_PARALYSIS")),
])
def test_a_clearly_visible_abnormality_is_still_not_healthy(name, symptom):
    r = screen_chicken(bird(sign(*symptom, clearly_visible=True, on_target=True)))
    assert r["health_status"] == "NOT_HEALTHY", name
    assert r["visible_abnormalities"] and r["recommendation"]


@pytest.mark.parametrize("symptom", [WOUND, EYE_SWOLLEN, ("head", "FACE_OR_HEAD_SWELLING"), ("comb", "COMB_WATTLE_SWELLING"),
                                     ("legs", "LEG_BOWING_OR_DEFORMITY"), ("comb", "COMB_WATTLE_DISCOLORATION_BLUE_PURPLE")])
def test_a_serious_sign_is_never_set_aside_even_when_the_observer_doubts_it(symptom):
    """It cannot be a finding on a doubt, but it can never become Healthy either: it stays unresolved and is re-looked at."""
    for doubt in (dict(normal_cause="shadow"), dict(clearly_visible=False), dict(normal_cause="lighting", clearly_visible=False)):
        r = screen_chicken(bird(sign(*symptom, **doubt)))
        assert r["health_status"] == "INSUFFICIENT_EVIDENCE", (symptom, doubt)
        assert r["normal_variations"] == []


def test_a_real_injury_next_to_a_set_aside_sign_is_still_reported_and_only_the_injury_is_named():
    r = screen_chicken(bird(sign(*RUFFLED, normal_cause="resting_posture"), sign(*WOUND)))
    assert r["health_status"] == "NOT_HEALTHY"
    assert r["visible_abnormalities"] == ["Wounds, torn skin or bleeding"] and r["normal_variations"] == ["Ruffled feathers"]


def test_negated_text_is_never_read_as_a_finding():
    """Structured status decides. 'no visible wound' on a NOT_OBSERVED row, or inside any evidence text, is not a wound."""
    clean = bird(sign(*WOUND, status="NOT_OBSERVED", evidence="no visible wound or bleeding"))
    assert status(clean) == "HEALTHY"
    assert status(bird(sign(*RUFFLED, status="NOT_OBSERVED", evidence="not ruffled; no wound; no swelling"))) == "HEALTHY"
    assert status(bird(sign(*WOUND, evidence="not a shadow: an open wound with bleeding"))) == "NOT_HEALTHY"


def test_one_chickens_wound_never_reaches_its_neighbour():
    first, second = screen_chicken(bird(sign(*WOUND))), screen_chicken(bird())
    assert [first["health_status"], second["health_status"]] == ["NOT_HEALTHY", "HEALTHY"]
    assert second["visible_abnormalities"] == [] and second["observations"] == []


# ------------------------------------------------------------------ local consistency check (no provider, no request)
def test_supported_not_healthy_is_preserved():
    out = hc.check(screen_chicken(bird(sign("wings", "WING_DROOP_OR_PARALYSIS", evidence="open wound on left wing"))), KB)
    assert out["health_status"] == "NOT_HEALTHY" and out["consistency"]["consistent"] is True


def test_not_healthy_with_nothing_supporting_it_is_not_kept_and_is_not_turned_into_healthy():
    clean = screen_chicken(bird())
    forged = {**clean, "status": "POSSIBLE_VISIBLE_ABNORMALITIES"}              # a verdict its own evidence does not support
    out = hc.check(forged, KB)
    assert out["health_status"] == "INSUFFICIENT_EVIDENCE" and out["consistency"]["consistent"] is False
    assert out["visible_abnormalities"] == [] and "no supported visible sign" in out["reasons"][0].lower()


def test_healthy_with_a_visible_sign_is_corrected_to_not_healthy():
    wounded = screen_chicken(bird(sign(*WOUND)))
    out = hc.check({**wounded, "status": "NO_VISIBLE_ABNORMALITIES"}, KB)
    assert out["health_status"] == "NOT_HEALTHY" and out["visible_abnormalities"] == ["Wounds, torn skin or bleeding"]


def test_healthy_without_enough_clear_evidence_becomes_insufficient():
    thin = screen_chicken(bird(hidden=ALL[2:]))                                # only two regions visible
    assert thin["health_status"] == "INSUFFICIENT_EVIDENCE"
    out = hc.check({**thin, "status": "NO_VISIBLE_ABNORMALITIES"}, KB)
    assert out["health_status"] == "INSUFFICIENT_EVIDENCE" and out["consistency"]["consistent"] is False


def test_a_sign_nobody_supplied_is_not_supporting_evidence():
    wounded = screen_chicken(bird(sign(*WOUND)))
    own = bird(sign(*RUFFLED, normal_cause="dirt"))                           # this chicken's OWN answer has no wound
    out = hc.check(wounded, KB, raw=own)
    assert out["health_status"] == "INSUFFICIENT_EVIDENCE" and out["consistency"]["consistent"] is False
    invented = {**wounded, "observations": [{**wounded["observations"][0], "symptom_id": "MADE_UP_SYMPTOM"}]}
    assert hc.check(invented, KB)["health_status"] == "INSUFFICIENT_EVIDENCE"


def test_a_serious_farmer_report_is_a_valid_reason_without_a_visible_sign():
    r = screen_chicken(bird(), farmer_reported=["SUDDEN_DEATHS"])
    assert r["status"] == "URGENT_VET_ASSESSMENT" and hc.check(r, KB)["consistency"]["consistent"] is True


def test_provider_unavailable_and_unresolved_results_pass_through_untouched():
    gone = screen_chicken(None)
    assert hc.check(gone, KB) is gone
    assert hc.check(screen_chicken(bird(hidden=ALL[2:])), KB)["health_status"] == "INSUFFICIENT_EVIDENCE"


# ------------------------------------------------------------------ the review layer
def reviewed(raw, verdict, weight=None):
    item = ReviewItem(index=0, raw=raw, screening=screen_chicken(raw), crop=b"\xff\xd8c", weight_kg=weight)
    groq = Fake("groq", ["g"], verdicts(lambda c, s: verdict))
    out, usage = review_screenings([item], scan_id=1, orchestrator=make_orch([groq]))
    return out[0], groq, usage


def test_the_reviewer_sees_the_observers_qualifiers_and_never_weight_market_fat_or_oil():
    raw = bird(sign(*FEATHER_LOSS, clearly_visible=False, normal_cause="normal_feathers", evidence="uneven patch"))
    _, groq, _ = reviewed({**raw, "observations": [sign(*FEATHER_LOSS, clearly_visible=True, evidence="uneven patch")]}, "SUPPORTED", weight=1.2)
    sent = json.loads(groq.calls[0]["user"])
    text = json.dumps(sent).lower()
    for banned in ("weight", "market", "kg", "oil", "fat", "1.2"):
        assert banned not in text.replace("market_ready", ""), banned
    assert sent["chickens"][0]["signs"][0]["observer_says_clearly_visible"] is True


def test_review_output_records_provenance_and_consistency_for_every_chicken():
    out, _, _ = reviewed(bird(sign(*WOUND)), "SUPPORTED")
    assert out["provenance"]["decision"] == "local_rule_engine" and out["provenance"]["review"][0]["stage"] == "health_reasoning"
    assert out["consistency"]["consistent"] is True and out["health_status"] == "NOT_HEALTHY"


def test_a_reviewer_that_calls_a_visible_wound_normal_cannot_make_the_chicken_healthy():
    out, _, _ = reviewed(bird(sign(*WOUND)), "POSSIBLY_NORMAL")
    assert out["health_status"] != "HEALTHY"


def test_groq_cannot_add_a_symptom_or_a_verdict_the_vision_model_did_not_supply():
    def script(model, user, images):
        return json.dumps({"items": [{"chicken": 0, "observations": [{"symptom": "SKIN_WOUNDS_OR_BLEEDING", "verdict": "SUPPORTED"}],
                                      "classification": "NOT_HEALTHY", "health_status": "NOT_HEALTHY"}]})
    raw = bird(sign(*RUFFLED, normal_cause="resting_posture"))                 # set aside locally: nothing for Groq to review
    item = ReviewItem(index=0, raw=raw, screening=screen_chicken(raw), crop=b"\xff\xd8c")
    groq = Fake("groq", ["g"], script)
    out, usage = review_screenings([item], scan_id=1, orchestrator=make_orch([groq]))
    assert groq.calls == [] and usage["requests"] == 0                        # a normal bird costs no review request
    assert out[0]["health_status"] == "HEALTHY"


def test_set_aside_signs_cost_no_extra_request():
    raw = bird(sign(*RUFFLED, normal_cause="resting_posture"), sign("feathers", "SOILED_VENT_FEATHERS", normal_cause="dirt"))
    _, groq, usage = reviewed(raw, "SUPPORTED")
    assert groq.calls == [] and usage["requests"] == 0


# ------------------------------------------------------------------ prompts
def test_the_vision_prompt_asks_for_evidence_qualifiers_and_still_forbids_diagnosis():
    from utils.health_observation import build_prompt
    p = build_prompt(2)
    assert "normal_cause" in p and "clearly_visible" in p and "on_target" in p
    assert "Do NOT name diseases" in p and "Never name a normal_cause for a plainly visible wound" in p


def test_the_reviewer_prompt_forbids_using_weight_as_health_evidence():
    from ai.agents import reasoning_prompt
    system, _ = reasoning_prompt([])
    assert "not market ready" in system and "never a reason" in system and "only see the text evidence" in system


def test_health_and_market_readiness_stay_separate_and_connected():
    ruffled_but_normal = screen_chicken(bird(sign(*RUFFLED, normal_cause="resting_posture")))
    wounded = screen_chicken(bird(sign(*WOUND)))
    ready = lambda weight, s: decide_market_readiness(weight, s["status"], "legacy_visual")
    assert ready(1.6, ruffled_but_normal)["market_status"] == "MARKET_LIKELY_READY"        # healthy and heavy enough: ready
    assert ready(1.2, ruffled_but_normal)["market_status"] == "NOT_MARKET_READY"           # healthy but light: NOT "unhealthy"
    assert ruffled_but_normal["health_status"] == "HEALTHY"
    assert ready(2.5, wounded)["market_ready"] is False                                    # a visible injury is never ready
    assert ready(1.6, screen_chicken(bird(sign(*WOUND, normal_cause="shadow"))))["market_ready"] is False   # unresolved: review, not ready
