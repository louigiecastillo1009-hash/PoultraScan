"""Health reliability: partial-coverage screening, structured result, bounded automatic recovery, market integration.

Everything here is rule logic over SYNTHETIC observations (no photo, no provider). It shows the rules and the recovery wiring behave
as designed; it says NOTHING about real-world disease-detection accuracy.
"""
import io

import pytest
from PIL import Image

from schemas.analysis_schema import ChickenObservation
from services import individual_assessment as ia
from services.health_engine import screen_chicken
from services.knowledge_loader import load_knowledge
from services.health_validator import evidence_sufficient
from utils.image_cropper import RECOVERY_PADDING_RATIO, crop_chicken_image
from utils.market_readiness import decide_market_readiness

V, P, N = "VISIBLE", "PARTLY_VISIBLE", "NOT_VISIBLE"
ALL = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]


def obs(visible=(), partly=(), signs=(), usable=True, blurry=False, chicken_visible=True, regions=None):
    ratings = regions if regions is not None else {r: (V if r in visible else P if r in partly else N) for r in ALL}
    return ChickenObservation.model_validate({
        "chicken_visible": chicken_visible,
        "image_quality": {"usable": usable, "blurry": blurry},
        "regions": ratings,
        "observations": [{"region": r, "symptom": s, "status": st, "evidence": e} for r, s, st, e in signs],
    })


def status(o):
    return screen_chicken(o)["status"]


# ------------------------------------------------------------------------------------------------ coverage rules
def test_fully_visible_clean_chicken_is_healthy():
    r = screen_chicken(obs(visible=ALL))
    assert r["status"] == "NO_VISIBLE_ABNORMALITIES" and r["health_status"] == "HEALTHY" and r["evidence_sufficient"] is True


@pytest.mark.parametrize("name,kwargs", [
    ("photographed from above", dict(visible=["feathers", "wings", "posture"], partly=["skin", "head"])),
    ("facing away from the camera", dict(visible=["feathers", "wings", "legs"], partly=["posture"])),
    ("legs partly hidden", dict(visible=["head", "eyes", "comb", "feathers"], partly=["legs", "feet"])),
    ("head turned down", dict(visible=["feathers", "wings", "posture", "legs"], partly=["head"])),
])
def test_ordinary_partial_views_are_assessable_when_enough_of_the_bird_is_seen(name, kwargs):
    assert status(obs(**kwargs)) == "NO_VISIBLE_ABNORMALITIES", name


@pytest.mark.parametrize("kwargs", [
    dict(visible=["feathers"]),                                                   # one region
    dict(visible=["feathers", "wings"], partly=["skin"]),                         # three regions, all one part of the bird
    dict(visible=["head"], partly=["eyes", "comb", "beak"]),                      # only one clearly visible
    dict(),                                                                       # nothing seen
])
def test_too_little_of_the_bird_is_never_called_healthy(kwargs):
    assert status(obs(**kwargs)) == "INSUFFICIENT_VISUAL_EVIDENCE"


def test_the_original_strict_rule_is_still_available():
    kb = load_knowledge()
    strict = kb.rules.model_copy(update={"allow_partial_coverage": False})
    assert evidence_sufficient(strict, {"feathers", "wings"}, {"skin", "legs"}) is False
    assert evidence_sufficient(kb.rules, {"feathers", "wings"}, {"skin", "legs"}) is True


def test_a_hidden_part_is_not_evidence_of_health_and_a_sign_in_it_is_not_trusted():
    o = obs(visible=ALL[:3] + ["feathers"], signs=[("legs", "LEG_BOWING_OR_DEFORMITY", "OBSERVED", "bent")])   # legs NOT_VISIBLE
    assert status(o) == "INSUFFICIENT_VISUAL_EVIDENCE"


def test_blurry_or_unusable_photo_and_missing_bird_need_a_retake():
    assert status(obs(visible=ALL, blurry=True)) == "RESCAN_REQUIRED"
    assert status(obs(visible=ALL, usable=False)) == "RESCAN_REQUIRED"
    assert status(obs(visible=ALL, chicken_visible=False)) == "RESCAN_REQUIRED"


# ------------------------------------------------------------------------------------------------ abnormalities are reported
@pytest.mark.parametrize("region,symptom,evidence", [
    ("skin", "SKIN_WOUNDS_OR_BLEEDING", "open wound on the back"),
    ("eyes", "EYE_SWOLLEN_OR_CLOSED", "swollen eye"),
    ("feathers", "FEATHER_LOSS_OR_DAMAGE", "bare patch on the back"),
])
def test_meaningful_visible_abnormality_is_not_healthy_with_the_observation_and_a_recommendation(region, symptom, evidence):
    r = screen_chicken(obs(visible=ALL, signs=[(region, symptom, "OBSERVED", evidence)]))
    assert r["health_status"] == "NOT_HEALTHY" and r["evidence_sufficient"] is True
    assert r["visible_abnormalities"] and r["recommendation"] in ("Health check recommended", "See a veterinarian")


def test_abnormality_in_a_partial_view_is_still_reported():
    r = screen_chicken(obs(visible=["feathers", "wings"], partly=["skin", "legs"], signs=[("skin", "SKIN_WOUNDS_OR_BLEEDING", "OBSERVED", "wound")]))
    assert r["health_status"] == "NOT_HEALTHY"


def test_structured_result_for_insufficient_evidence_asks_for_a_clearer_photo_and_invents_nothing():
    r = screen_chicken(obs(visible=["feathers"]))
    assert r["health_status"] == "INSUFFICIENT_EVIDENCE" and r["evidence_sufficient"] is False
    assert r["visible_abnormalities"] == [] and "body and head" in r["recommendation"]
    assert r["assessment_type"] == "VISUAL_SCREENING"


def test_missing_response_fields_and_malformed_output_never_become_healthy():
    assert status(ChickenObservation.model_validate({})) == "INSUFFICIENT_VISUAL_EVIDENCE"             # no region ratings at all
    assert screen_chicken(None)["health_status"] == "INSUFFICIENT_EVIDENCE"                              # provider returned nothing
    assert screen_chicken({"regions": "garbage", "chicken_visible": "maybe"})["health_status"] in ("INSUFFICIENT_EVIDENCE",)


# ------------------------------------------------------------------------------------------------ bounded recovery
GOOD = obs(visible=ALL)
TIGHT = obs(visible=["feathers"])                                    # the first look: crop too tight


def run(first, second, **kw):
    observations = list(first)
    screenings = [screen_chicken(o) for o in observations]
    calls = []

    def observe(crops):
        calls.append(len(crops))
        if isinstance(second, Exception):
            raise second
        return (second if callable(second) is False else second(crops)), {"requests": 1}

    usage = ia.recover_unresolved_health(observe, lambda i: f"crop-{i}".encode(), observations, screenings,
                                         lambda o: screen_chicken(o), **kw)
    return usage, observations, screenings, calls


def test_an_unsettled_chicken_gets_one_batched_second_look_and_is_resolved_in_place():
    usage, observations, screenings, calls = run([TIGHT], [GOOD])
    assert calls == [1] and usage["requests"] == 1 and usage["resolved"] == 1
    assert screenings[0]["status"] == "NO_VISIBLE_ABNORMALITIES" and observations[0] is GOOD
    assert screenings[0]["health_recovery"] == {"attempted": True, "initial_status": "INSUFFICIENT_VISUAL_EVIDENCE", "resolved": True}


def test_recovery_reports_a_real_abnormality_it_finds_it_never_forces_healthy():
    sick = obs(visible=ALL, signs=[("eyes", "EYE_SWOLLEN_OR_CLOSED", "OBSERVED", "swollen")])
    _, _, screenings, _ = run([TIGHT], [sick])
    assert screenings[0]["health_status"] == "NOT_HEALTHY"


def test_chickens_that_are_already_settled_cost_no_request():
    usage, _, screenings, calls = run([GOOD, obs(visible=ALL, signs=[("skin", "SKIN_WOUNDS_OR_BLEEDING", "OBSERVED", "w")])], [GOOD])
    assert calls == [] and usage["attempted"] == 0 and usage["requests"] == 0


def test_only_the_unsettled_chickens_are_resent_and_each_answer_lands_on_its_own_chicken():
    wound = obs(visible=ALL, signs=[("skin", "SKIN_WOUNDS_OR_BLEEDING", "OBSERVED", "w")])
    usage, observations, screenings, calls = run([GOOD, TIGHT, wound, TIGHT], [GOOD, wound])
    assert calls == [2] and usage["resolved_indices"] == [1, 3]
    assert [s["health_status"] for s in screenings] == ["HEALTHY", "HEALTHY", "NOT_HEALTHY", "NOT_HEALTHY"]
    assert observations[0] is GOOD and observations[1] is GOOD and observations[3] is wound


def test_a_second_look_that_is_still_unclear_keeps_the_first_result_and_says_it_was_tried():
    usage, observations, screenings, _ = run([TIGHT], [obs(visible=["feathers"])])
    assert usage["resolved"] == 0 and usage["unresolved_indices"] == [0]
    assert screenings[0]["health_status"] == "INSUFFICIENT_EVIDENCE"
    assert screenings[0]["health_recovery"]["resolved"] is False and observations[0] is TIGHT


def test_a_blurry_photo_that_stays_blurry_is_not_forced_healthy():
    _, _, screenings, _ = run([obs(visible=ALL, blurry=True)], [obs(visible=ALL, blurry=True)])
    assert screenings[0]["status"] == "RESCAN_REQUIRED"


def test_provider_timeout_malformed_and_misaligned_answers_change_nothing():
    for second in (TimeoutError("slow"), [], [GOOD, GOOD], [None]):
        usage, observations, screenings, _ = run([TIGHT], second)
        assert screenings[0]["health_status"] == "INSUFFICIENT_EVIDENCE" and observations[0] is TIGHT, second


def test_a_missing_or_invalid_crop_never_breaks_the_scan():
    observations, screenings = [TIGHT], [screen_chicken(TIGHT)]

    def bad_crop(i):
        raise ValueError("Invalid chicken bounding box; please run detection again.")

    usage = ia.recover_unresolved_health(lambda c: ([GOOD], {"requests": 1}), bad_crop, observations, screenings, screen_chicken)
    assert usage["resolved"] == 0 and usage["requests"] == 0 and screenings[0]["health_status"] == "INSUFFICIENT_EVIDENCE"


def test_a_provider_outage_is_not_retried_as_a_crop_problem():
    usage, _, _, calls = run([None], [GOOD])                          # no observation arrived: the existing gap retry owns this
    assert calls == [] and usage["attempted"] == 0


def test_recovery_is_capped_per_scan():
    usage, _, _, calls = run([TIGHT] * 9, lambda crops: [GOOD] * len(crops))
    assert usage["attempted"] == ia.MAX_RETRY_CROPS and calls == [ia.MAX_RETRY_CROPS]


def test_an_existing_weight_guess_is_never_replaced_by_the_second_look():
    first = screen_chicken(TIGHT)
    first["visual_weight_kg"] = 1.7
    better = GOOD.model_copy(update={"visual_weight_kg": 2.4})
    observations, screenings = [TIGHT], [first]
    ia.recover_unresolved_health(lambda c: ([better], {"requests": 1}), lambda i: b"", observations, screenings, screen_chicken)
    assert screenings[0]["visual_weight_kg"] == 1.7 and screenings[0]["health_status"] == "HEALTHY"


# ------------------------------------------------------------------------------------------------ crops
def test_the_wider_crop_keeps_the_same_chicken_at_its_centre_and_a_bad_box_is_rejected():
    img = Image.new("RGB", (1000, 800), "white")
    buf = io.BytesIO()
    img.save(buf, "JPEG")
    tight = Image.open(io.BytesIO(crop_chicken_image(buf.getvalue(), 500, 400, 200, 200)))
    wide = Image.open(io.BytesIO(crop_chicken_image(buf.getvalue(), 500, 400, 200, 200, padding=RECOVERY_PADDING_RATIO)))
    assert wide.size[0] > tight.size[0] and wide.size[1] > tight.size[1]
    assert wide.size == (340, 340)                                     # 200 + 2 * 35%
    with pytest.raises(ValueError):
        crop_chicken_image(buf.getvalue(), 5000, 5000, 10, 10, padding=RECOVERY_PADDING_RATIO)


# ------------------------------------------------------------------------------------------------ market readiness
@pytest.mark.parametrize("visible,weight,expected", [
    (ALL, 1.5, "MARKET_LIKELY_READY"),          # healthy at the target
    (ALL, 1.2, "NOT_MARKET_READY"),             # healthy but small: not market ready, NOT "not healthy"
    (["feathers"], 1.9, "PENDING_ASSESSMENT"),  # unresolved health: needs review
])
def test_health_and_market_readiness_stay_separate_and_connected(visible, weight, expected):
    s = screen_chicken(obs(visible=visible))
    assert decide_market_readiness(weight, s["status"], "legacy_visual")["market_status"] == expected
    if weight < 1.5:
        assert s["health_status"] == "HEALTHY"


def test_not_healthy_is_never_market_ready_and_a_recovered_chicken_is_judged_on_its_recovered_health():
    sick = screen_chicken(obs(visible=ALL, signs=[("skin", "SKIN_WOUNDS_OR_BLEEDING", "OBSERVED", "w")]))
    assert decide_market_readiness(2.0, sick["status"], "legacy_visual")["market_ready"] is False
    _, _, screenings, _ = run([TIGHT], [GOOD])
    assert decide_market_readiness(1.6, screenings[0]["status"], "legacy_visual")["market_status"] == "MARKET_LIKELY_READY"
