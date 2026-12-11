"""Authority rules of the review agents, scenarios A-E, and market readiness."""
import json

import pytest

from ai.agents import ReviewItem, review_screenings
from ai_fakes import Fake, make_orch, raw_obs, verdicts
from services.health_engine import screen_chicken
from utils.market_readiness import decide_market_readiness

NONSPECIFIC = ("feathers", "FEATHERS_RUFFLED", "OBSERVED")
SUGGESTIVE = ("feet", "CURLED_TOES", "OBSERVED")
URGENT = ("head", "TORTICOLLIS", "OBSERVED")
MOBILITY = ("legs", "LEG_BOWING_OR_DEFORMITY", "OBSERVED")


def item(index, observations=(), weight=None, crop=b"\xff\xd8crop", hidden=()):
    raw = raw_obs(observations, hidden)
    return ReviewItem(index=index, raw=raw, screening=screen_chicken(raw), crop=crop, weight_kg=weight)


def review(items, providers, **settings):
    orch = make_orch(providers, **settings)
    out, usage = review_screenings(items, scan_id=1, orchestrator=orch)
    return out, usage, orch


def sup(_c, _s):
    return "SUPPORTED"


# ---- Scenario A: nothing to review -> no AI request at all ----------------------

def test_clean_chickens_cost_zero_extra_requests():
    groq = Fake("groq", ["g"], verdicts(sup))
    out, usage, _ = review([item(0), item(1, weight=2.0)], [groq])
    assert groq.calls == [] and usage["requests"] == 0
    assert all(o["status"] == "NO_VISIBLE_ABNORMALITIES" for o in out)


def test_invalid_scan_is_not_sent_to_any_provider():
    bad = ReviewItem(index=0, raw=None, screening=screen_chicken(None))
    groq = Fake("groq", ["g"], verdicts(sup))
    out, usage, _ = review([bad], [groq])
    assert groq.calls == [] and out[0]["status"] == "RESCAN_REQUIRED"


# ---- Scenario B: flagged chicken ------------------------------------------------

def test_agreement_never_confirms_or_upgrades_anything():
    groq = Fake("groq", ["g"], verdicts(sup))
    before = item(0, [SUGGESTIVE])
    out, usage, _ = review([before], [groq])
    assert usage["requests"] == 1                      # reasoner only; nothing disputed, weight unknown
    assert out[0]["status"] == before.screening["status"] == "FURTHER_EXAMINATION_RECOMMENDED"
    assert out[0]["diagnosis_confirmed"] is False
    assert out[0]["review"]["independent_visual_confirmation"] is False   # text agreement is not vision
    assert out[0]["review"]["adjustments"] == []


def test_one_dispute_downgrades_a_nonspecific_sign_but_never_to_healthy():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "POSSIBLY_NORMAL"),)
    out, _, _ = review([item(0, [NONSPECIFIC])], [groq])
    assert out[0]["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"      # inconclusive, NOT healthy
    assert out[0]["status"] != "NO_VISIBLE_ABNORMALITIES"
    assert out[0]["review"]["adjustments"][0]["action"] == "downgraded_to_uncertain"
    assert out[0]["review"]["initial_status"] == "POSSIBLE_VISIBLE_ABNORMALITIES"


def test_suggestive_sign_needs_two_independent_reviewers_to_be_downgraded():
    groq = Fake("groq", ["g-model"], verdicts(lambda c, s: "UNSUPPORTED"))
    out, usage, _ = review([item(0, [SUGGESTIVE])], [groq])        # no second model exists
    assert out[0]["status"] == "FURTHER_EXAMINATION_RECOMMENDED"   # one dispute is not enough
    assert out[0]["review"]["adjustments"][0]["action"] == "kept_disputed"
    assert {s["outcome"] for s in out[0]["review"]["stages"]} == {"completed", "no_independent_model"}

    groq = Fake("groq", ["g-model"], verdicts(lambda c, s: "UNSUPPORTED"))
    cloud = Fake("cloudflare", ["c-model"], verdicts(lambda c, s: "UNSUPPORTED"))
    out, usage, _ = review([item(0, [SUGGESTIVE])], [groq, cloud])
    assert out[0]["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert usage["requests"] == 2 and cloud.calls[0]["model"] == "c-model"


def test_two_text_reviewers_cannot_downgrade_a_serious_sign():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "UNSUPPORTED"))
    cloud = Fake("cloudflare", ["c"], verdicts(lambda c, s: "UNSUPPORTED"))
    out, _, _ = review([item(0, [URGENT])], [groq, cloud])
    assert out[0]["status"] == "URGENT_VET_ASSESSMENT"
    assert out[0]["review"]["adjustments"][0]["action"] == "kept_disputed"


def test_serious_concern_on_a_market_weight_bird_is_verified_even_if_reasoner_agrees():
    groq = Fake("groq", ["g"], verdicts(sup))
    cloud = Fake("cloudflare", ["c"], verdicts(sup))
    out, usage, _ = review([item(0, [SUGGESTIVE], weight=2.0)], [groq, cloud])
    assert len(groq.calls) == len(cloud.calls) == 1               # decision-relevant -> verified
    assert out[0]["status"] == "FURTHER_EXAMINATION_RECOMMENDED"    # agreement changed nothing
    light = review([item(0, [SUGGESTIVE], weight=1.0)], [Fake("groq", ["g"], verdicts(sup)),
                                                         Fake("cloudflare", ["c"], verdicts(sup))])
    assert light[1]["requests"] == 1                                 # below target: not market-relevant


def test_reviewers_cannot_invent_findings_or_diagnose():
    def script(model, user, images):
        return json.dumps({"items": [{"chicken": 0, "observations": [
            {"symptom": "COMB_WATTLE_NECROSIS_OR_DARK_SCABS", "verdict": "SUPPORTED"},   # never sent
            {"symptom": "FEATHERS_RUFFLED", "verdict": "POSSIBLY_NORMAL"}],
            "additional_evidence": ["hack_the_planet"], "disease": "AVIAN_INFLUENZA", "probability": 0.98}]})
    out, _, _ = review([item(0, [NONSPECIFIC])], [Fake("groq", ["g"], script)])
    final = out[0]
    assert "AVIAN_INFLUENZA" not in json.dumps(final) and "0.98" not in json.dumps(final)
    assert final["possible_conditions"] == []
    assert "additional_evidence_requests" not in final


def test_multiple_chickens_are_batched_and_isolated():
    def verdict_for(chicken, symptom):
        return "POSSIBLY_NORMAL" if chicken == 1 else "SUPPORTED"      # only chicken 1 disputed
    groq = Fake("groq", ["g"], verdicts(verdict_for))
    items = [item(0, [NONSPECIFIC]), item(1, [NONSPECIFIC]), item(2)]
    out, usage, _ = review(items, [groq])
    assert len(groq.calls) == 1                                       # one batched request, not 2
    assert [o["status"] for o in out] == ["POSSIBLE_VISIBLE_ABNORMALITIES",
                                          "INSUFFICIENT_VISUAL_EVIDENCE", "NO_VISIBLE_ABNORMALITIES"]
    sent = json.loads(groq.calls[0]["user"])["chickens"]
    assert [c["chicken"] for c in sent] == [0, 1]                     # chicken 2 never leaves the server
    assert all(not call["images"] for call in groq.calls)         # reasoners get no image


def test_prompts_are_compact_structured_and_contain_no_secrets_or_whole_kb():
    groq = Fake("groq", ["g"], verdicts(sup))
    review([item(0, [SUGGESTIVE])], [groq])
    user = groq.calls[0]["user"]
    assert len(user) < 3500 and "veterinary_recommendation" not in user and "references" not in user


# ---- Scenario C: unresolved visual concern --------------------------------------

def visual_script(answer):
    def script(model, user, images):
        signs = json.loads(user)["signs"]
        return json.dumps({"signs": [{"symptom": s["symptom"], "status": answer} for s in signs]})
    return script


def verifier_wanting_visual():
    return verdicts(lambda c, s: "NEEDS_MORE_EVIDENCE", extra={"CURLED_TOES": {"request_visual": True}})


def test_independent_visual_recheck_that_does_not_see_the_sign_downgrades_it():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "NEEDS_MORE_EVIDENCE"))
    cloud = Fake("cloudflare", ["c"], lambda model, user, images: (
        visual_script("NOT_OBSERVED")(model, user, images) if images else verifier_wanting_visual()(model, user, images)),
        vision=["c-vision"])
    out, usage, _ = review([item(0, [SUGGESTIVE])], [groq, cloud])
    assert any(c["images"] for c in cloud.calls)                    # crop only, to the vision model
    assert out[0]["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert out[0]["review"]["independent_visual_confirmation"] is False


def test_visual_confirmation_is_only_claimed_after_a_vision_model_actually_saw_it():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "NEEDS_MORE_EVIDENCE"))
    cloud = Fake("cloudflare", ["c"], lambda model, user, images: (
        visual_script("OBSERVED")(model, user, images) if images else verifier_wanting_visual()(model, user, images)),
        vision=["c-vision"])
    out, _, _ = review([item(0, [SUGGESTIVE])], [groq, cloud])
    assert out[0]["status"] == "FURTHER_EXAMINATION_RECOMMENDED"
    assert out[0]["review"]["independent_visual_confirmation"] is True


def test_without_a_vision_provider_more_evidence_is_requested_not_guessed():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "NEEDS_MORE_EVIDENCE"))
    cloud = Fake("cloudflare", ["c"], verifier_wanting_visual())       # text-only
    out, _, _ = review([item(0, [SUGGESTIVE])], [groq, cloud])
    assert out[0]["review"]["independent_visual_confirmation"] is False
    assert any("closer" in t.lower() for t in out[0]["additional_evidence_requests"])
    assert all(not c["images"] for c in groq.calls + cloud.calls)   # no text model got an image


def test_mobility_concerns_always_ask_for_video_evidence():
    out, _, _ = review([item(0, [MOBILITY])], [Fake("groq", ["g"], verdicts(sup))])
    assert any("video" in t.lower() for t in out[0]["additional_evidence_requests"])
    final, _, _ = review([item(0, [MOBILITY])], [])    # even with every provider unavailable
    assert final[0]["status"] != "NO_VISIBLE_ABNORMALITIES"


def test_visual_rechecks_are_capped_per_scan():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "NEEDS_MORE_EVIDENCE"))
    cloud = Fake("cloudflare", ["c"], lambda model, user, images: (
        visual_script("OBSERVED")(model, user, images) if images else verifier_wanting_visual()(model, user, images)),
        vision=["c-vision"])
    items = [item(i, [SUGGESTIVE]) for i in range(4)]
    _, usage, _ = review(items, [groq, cloud], max_visual_rechecks=2)
    assert sum(1 for c in cloud.calls if c["images"]) == 2


# ---- Scenario D: provider failure -----------------------------------------------

def test_reasoner_failure_falls_back_for_that_task_only_and_keeps_results():
    groq = Fake("groq", ["g"], lambda *a: __import__("ai.providers", fromlist=["x"]).ProviderError("quota"))
    router = Fake("openrouter", ["r"], verdicts(lambda c, s: "POSSIBLY_NORMAL"))
    out, usage, orch = review([item(0, [NONSPECIFIC])], [groq, router])
    assert out[0]["status"] == "INSUFFICIENT_VISUAL_EVIDENCE" and orch.cooling_down("groq")
    assert usage["by_task"]["health_reasoning"]["failed"] == 1


def test_total_provider_failure_leaves_the_local_screening_untouched():
    from ai.providers import ProviderError
    down = Fake("groq", ["g"], lambda *a: ProviderError("timeout"))
    base = item(0, [SUGGESTIVE])
    out, usage, _ = review([base], [down])
    assert out[0]["status"] == base.screening["status"]
    assert out[0]["review"]["review_unavailable"] is True
    assert out[0]["status"] not in ("NO_VISIBLE_ABNORMALITIES",)


def test_agents_can_be_switched_off_entirely():
    groq = Fake("groq", ["g"], verdicts(sup))
    out, usage, _ = review([item(0, [SUGGESTIVE])], [groq], agents_enabled=False)
    assert groq.calls == [] and out[0]["status"] == "FURTHER_EXAMINATION_RECOMMENDED"


def test_scan_request_budget_caps_all_agents_together():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "UNSUPPORTED"))
    cloud = Fake("cloudflare", ["c"], verdicts(lambda c, s: "UNSUPPORTED"))
    _, usage, _ = review([item(0, [SUGGESTIVE])], [groq, cloud], max_requests_per_scan=1)
    assert usage["requests"] == 1


# ---- market readiness is deterministic and independent of any AI -----------------

@pytest.mark.parametrize("weight,status,expected,ready", [
    (2.0, "NO_VISIBLE_ABNORMALITIES", "MARKET_READY_PRELIMINARY", True),
    (1.0, "NO_VISIBLE_ABNORMALITIES", "NOT_MARKET_READY", False),
    (2.0, "POSSIBLE_VISIBLE_ABNORMALITIES", "PENDING_HEALTH_REVIEW", False),
    (2.0, "FURTHER_EXAMINATION_RECOMMENDED", "PENDING_HEALTH_REVIEW", False),
    (2.0, "INSUFFICIENT_VISUAL_EVIDENCE", "PENDING_ASSESSMENT", False),
    (2.0, "URGENT_VET_ASSESSMENT", "URGENT_EXAMINATION_REQUIRED", False),
    (2.0, "RESCAN_REQUIRED", "RESCAN_REQUIRED", False),
    (None, "NO_VISIBLE_ABNORMALITIES", "PENDING_ASSESSMENT", False),
    (1.0, "URGENT_VET_ASSESSMENT", "URGENT_EXAMINATION_REQUIRED", False),   # serious beats weight
])
def test_market_readiness_outcomes(weight, status, expected, ready):
    result = decide_market_readiness(weight, status)
    assert result["market_status"] == expected and result["market_ready"] is ready


def test_ready_note_is_marked_preliminary_and_not_certification():
    note = decide_market_readiness(2.0, "NO_VISIBLE_ABNORMALITIES")["market_ready_note"]
    assert "not a veterinary or food-safety certification" in note


def test_ai_downgrade_leads_to_pending_not_ready_never_to_automatic_approval():
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "POSSIBLY_NORMAL"))
    out, _, _ = review([item(0, [NONSPECIFIC], weight=2.5)], [groq])
    assert decide_market_readiness(2.5, out[0]["status"])["market_ready"] is False


# ---- provider-failure scenarios through the review pipeline (Cloudflare era) ---------------

def test_groq_down_cloudflare_takes_over_health_reasoning():
    from ai.providers import ProviderError
    groq = Fake("groq", ["g"], lambda *a: ProviderError("quota"))
    cloud = Fake("cloudflare", ["c"], verdicts(lambda c, s: "POSSIBLY_NORMAL"))
    out, usage, _ = review([item(0, [NONSPECIFIC])], [groq, cloud])
    stage = out[0]["review"]["stages"][0]
    assert stage["stage"] == "health_reasoning" and stage["provider"] == "cloudflare"
    assert out[0]["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"


def test_cloudflare_daily_quota_exhausted_mid_scan_verification_moves_to_another_provider(monkeypatch, tmp_path):
    import httpx
    from ai.config import ProviderConfig
    from ai.providers import CloudflareProvider
    from ai.quota import NeuronLedger
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(
        429, json={"success": False, "result": None, "errors": [{"code": 3036, "message": "used up"}]}))
    cfg = ProviderConfig("cloudflare", True, "TOK", models=("@cf/x/y",), account_id="A",
                         base_url="https://api.cloudflare.com/client/v4/accounts")
    cloud = CloudflareProvider(cfg, NeuronLedger(str(tmp_path / "u.json"), 10000, 1000))
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "UNSUPPORTED"))
    router = Fake("openrouter", ["r"], verdicts(lambda c, s: "UNSUPPORTED"))
    out, usage, orch = review([item(0, [SUGGESTIVE])], [groq, cloud, router])
    verification = [s for s in out[0]["review"]["stages"] if s["stage"] == "evidence_verification"][0]
    assert verification["outcome"] == "completed" and verification["provider"] == "openrouter"
    assert out[0]["status"] == "INSUFFICIENT_VISUAL_EVIDENCE"       # two different models disputed it
    assert orch.cooling_down("cloudflare") and usage["by_task"]["evidence_verification"]["failed"] == 1


def test_every_provider_down_returns_unavailable_review_never_a_guess():
    from ai.providers import ProviderError
    dead = lambda *a: ProviderError("unavailable")  # noqa: E731
    out, usage, _ = review([item(0, [SUGGESTIVE], weight=2.0)],
                           [Fake("groq", ["g"], dead), Fake("cloudflare", ["c"], dead),
                            Fake("openrouter", ["r"], dead), Fake("gemini", ["x"], dead)])
    assert out[0]["review"]["review_unavailable"] is True
    assert out[0]["status"] == "FURTHER_EXAMINATION_RECOMMENDED"     # local rules untouched, not healthy
    assert decide_market_readiness(2.0, out[0]["status"])["market_status"] == "PENDING_HEALTH_REVIEW"
    assert usage["requests"] <= 6


def test_all_vision_providers_down_yields_no_fabricated_observation(monkeypatch):
    import json as _json
    import ai.orchestrator as orchestrator_module
    from ai.providers import ProviderError
    from utils import health_observation as ho
    monkeypatch.setattr(ho, "_observe_gemini", lambda chunk: (_ for _ in ()).throw(ho.HealthObservationError("down")))
    dead = lambda *a: ProviderError("unavailable")  # noqa: E731
    monkeypatch.setattr(orchestrator_module, "_instance", make_orch([
        Fake("groq", ["g"], dead, vision=["gv"]), Fake("cloudflare", ["c"], dead, vision=["cv"])]))
    monkeypatch.setitem(__import__("sys").modules, "utils.openrouter_vision", None)
    results, meta = ho.observe_chickens([b"\xff\xd8x"])
    assert results == [None] and meta["failed"] is True
    assert screen_chicken(results[0])["status"] == "RESCAN_REQUIRED"
    assert decide_market_readiness(2.0, "RESCAN_REQUIRED")["market_status"] == "RESCAN_REQUIRED"
