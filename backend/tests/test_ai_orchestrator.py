"""Routing, capability checks, fallback, budgets and provider adapters (no network)."""
import json

import httpx
import pytest

from ai.config import load_settings
from ai.orchestrator import ScanBudget, extract_json
from ai.providers import ChatCompletionsProvider, ProviderError
from ai_fakes import Fake, make_orch

OK = json.dumps({"ok": True})


def run(orch, task="health_reasoning", **kw):
    budget = kw.pop("budget", None) or ScanBudget(orch.settings)
    res = orch.run_json(task, system="s", user="u", validate=lambda d: d, budget=budget, **kw)
    return res, budget


def test_only_free_openrouter_models_are_ever_used(monkeypatch):
    monkeypatch.setenv("OPENROUTER_VISION_MODELS", "a/model:free,paid/model")
    assert load_settings().providers["openrouter"].models == ("a/model:free",)


def test_routes_can_be_overridden_and_unknown_providers_dropped(monkeypatch):
    monkeypatch.setenv("AI_ROUTE_HEALTH_REASONING", "cloudflare,nope,groq")
    assert load_settings().routes["health_reasoning"] == ["cloudflare", "groq"]


def test_text_only_provider_never_receives_an_image_task():
    groq = Fake("groq", ["g-text"], lambda *a: OK)                      # no vision models
    cloud = Fake("cloudflare", ["c-text"], lambda *a: OK, vision=["c-vision"])
    orch = make_orch([groq, cloud])
    res, _ = run(orch, "visual_verification", images=[b"img"])
    assert res.ok and res.provider == "cloudflare" and res.model == "c-vision"
    assert groq.calls == []
    # a text model used with images is refused at the adapter level too
    with pytest.raises(ProviderError) as err:
        cloud.complete(model="c-text", system="s", user="u", max_tokens=10, images=[b"x"])
    assert err.value.kind == "unsupported"


def test_quota_failure_falls_back_for_that_task_and_cools_the_provider_down():
    groq = Fake("groq", ["g1", "g2"], lambda *a: ProviderError("quota", "429", retry_after=30))
    router = Fake("openrouter", ["r1"], lambda *a: OK)
    orch = make_orch([groq, router])
    res, budget = run(orch)
    assert res.ok and res.provider == "openrouter"
    assert len(groq.calls) == 1                      # remaining groq model skipped after quota
    assert orch.cooling_down("groq")
    res2, _ = run(orch)                              # next scan skips the resting provider entirely
    assert res2.ok and len(groq.calls) == 1
    assert [a["outcome"] for a in budget.attempts] == ["quota", "ok"]


def test_invalid_output_moves_on_without_retrying_the_same_model():
    bad = Fake("groq", ["g1"], lambda *a: "not json at all")
    good = Fake("openrouter", ["r1"], lambda *a: OK)
    res, budget = run(make_orch([bad, good]))
    assert res.ok and res.provider == "openrouter" and len(bad.calls) == 1
    assert budget.attempts[0]["outcome"] == "invalid"


def test_failure_of_every_provider_is_reported_not_guessed():
    orch = make_orch([Fake("groq", ["g1"], lambda *a: ProviderError("timeout")),
                      Fake("openrouter", ["r1"], lambda *a: ProviderError("unavailable"))])
    res, _ = run(orch)
    assert res.ok is False and res.value is None and res.reason in ("timeout", "unavailable")


def test_request_and_attempt_budgets_are_hard_limits():
    always_bad = lambda *a: "nope"  # noqa: E731
    orch = make_orch([Fake("groq", ["a", "b", "c", "d"], always_bad)], max_attempts_per_task=2)
    res, budget = run(orch)
    assert not res.ok and res.attempts == 2 and budget.requests == 2
    tight = make_orch([Fake("groq", ["a", "b"], always_bad)], max_requests_per_scan=1)
    res, budget = run(tight)
    assert budget.requests == 1 and res.reason == "budget_exhausted"


def test_verifier_never_reuses_the_reasoners_model():
    only = Fake("groq", ["same-model"], lambda *a: OK)
    orch = make_orch([only])
    res, _ = run(orch, "evidence_verification", avoid=frozenset({("groq", "same-model")}))
    assert not res.ok and only.calls == []


def test_missing_token_usage_is_reported_as_unavailable_not_zero():
    class Silent(Fake):
        def _send(self, *a):
            return OK, None, None
    orch = make_orch([Silent("groq", ["g"], None)])
    _, budget = run(orch)
    assert budget.summary()["by_task"]["health_reasoning"]["tokens_reported"] is False


def test_status_snapshot_exposes_no_secrets():
    orch = make_orch([Fake("groq", ["g"], lambda *a: OK, key="super-secret-key")])
    run(orch)
    assert "super-secret-key" not in json.dumps(orch.status())
    assert orch.status()["providers"]["groq"]["usage"]["requests"] == 1


def test_extract_json_handles_fences_and_prose():
    assert extract_json('```json\n{"a":1}\n```') == {"a": 1}
    assert extract_json('Sure! {"a": [1,2]} done') == {"a": [1, 2]}
    with pytest.raises(ValueError):
        extract_json("nothing here")


# --- generic chat-completions adapter (Groq/OpenRouter) with a mocked HTTP layer --------------

def _provider(json_mode=False):
    from ai.config import ProviderConfig
    return ChatCompletionsProvider(ProviderConfig(
        "groq", True, "KEY123", models=("m",), vision_models=("mv",),
        base_url="https://api.groq.com/openai/v1/chat/completions", json_mode=json_mode))


def test_chat_adapter_request_shape_and_usage(monkeypatch):
    seen = {}

    def fake_post(url, json=None, headers=None, timeout=None):
        seen.update(url=url, json=json, headers=headers)
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}],
                                         "usage": {"prompt_tokens": 7, "completion_tokens": 3}})
    monkeypatch.setattr(httpx, "post", fake_post)
    result = _provider(True).complete(model="mv", system="s", user="u", max_tokens=50, images=[b"\xff\xd8x"])
    assert seen["headers"]["Authorization"] == "Bearer KEY123"
    assert seen["json"]["response_format"] == {"type": "json_object"}
    assert seen["json"]["messages"][1]["content"][1]["image_url"]["url"].startswith("data:image/jpeg;base64,")
    assert (result.prompt_tokens, result.output_tokens) == (7, 3)


@pytest.mark.parametrize("status,kind", [(401, "auth"), (402, "payment"), (429, "quota"), (503, "unavailable")])
def test_chat_adapter_maps_http_errors_without_leaking_bodies(monkeypatch, status, kind):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(status, text="KEY123 leaked?"))
    with pytest.raises(ProviderError) as err:
        _provider().complete(model="m", system="s", user="u", max_tokens=5)
    assert err.value.kind == kind and "KEY123" not in str(err.value)


def test_payment_required_rests_the_provider_for_an_hour_and_the_scan_continues(monkeypatch):
    import time
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(402, text=""))
    orch = make_orch([_provider(), Fake("openrouter", ["r"], lambda *a: OK)])
    res, budget = run(orch, "health_reasoning")
    assert res.ok and res.provider == "openrouter" and budget.attempts[0]["outcome"] == "payment"
    assert orch._cooldown["groq"] - time.monotonic() > 3000


def test_timeout_is_normalised(monkeypatch):
    def boom(*a, **k):
        raise httpx.ReadTimeout("slow")
    monkeypatch.setattr(httpx, "post", boom)
    with pytest.raises(ProviderError) as err:
        _provider().complete(model="m", system="s", user="u", max_tokens=5)
    assert err.value.kind == "timeout"


# --- Cloudflare Workers AI -------------------------------------------------------------------

from datetime import datetime, timezone  # noqa: E402

from ai.config import ProviderConfig  # noqa: E402
from ai.providers import (  # noqa: E402
    CloudflareProvider, classify_cloudflare_error, extract_cloudflare_text,
)
from ai.quota import NeuronLedger  # noqa: E402

QWEN = "@cf/qwen/qwen3-30b-a3b-fp8"
LLAMA = "@cf/meta/llama-3.2-11b-vision-instruct"


class Clock:
    def __init__(self, iso="2026-12-11T10:00:00+00:00"):
        self.t = datetime.fromisoformat(iso)

    def __call__(self):
        return self.t


def cf(tmp_path, models=(LLAMA,), vision=(), clock=None, budget=10000, margin=1000):
    ledger = NeuronLedger(str(tmp_path / "usage.json"), budget, margin, clock or Clock())
    cfg = ProviderConfig("cloudflare", True, "CFTOKEN", models=tuple(models), vision_models=tuple(vision),
                         timeout_s=5, base_url="https://api.cloudflare.com/client/v4/accounts",
                         account_id="ACC123", max_output_tokens=800)
    return CloudflareProvider(cfg, ledger)


def envelope(result, **extra):
    return httpx.Response(200, json={"result": result, "success": True, "errors": [], "messages": [], **extra})


def cf_error(status, code, message="boom"):
    return httpx.Response(status, json={"result": None, "success": False,
                                        "errors": [{"code": code, "message": message}], "messages": []})


def test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(monkeypatch):
    for name in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_AI_ENABLED",
                 "CLOUDFLARE_MODEL", "CLOUDFLARE_FREE_ONLY"):
        monkeypatch.delenv(name, raising=False)
    assert load_settings().providers["cloudflare"].usable is False          # nothing set: app still starts
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "tok")
    assert load_settings().providers["cloudflare"].usable is False          # token alone is not enough
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "acc")
    assert load_settings().providers["cloudflare"].usable is True
    monkeypatch.setenv("CLOUDFLARE_AI_ENABLED", "false")
    assert load_settings().providers["cloudflare"].usable is False          # explicit off wins


def test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(monkeypatch):
    monkeypatch.delenv("CLOUDFLARE_MODEL", raising=False)
    assert QWEN not in load_settings().providers["cloudflare"].models
    monkeypatch.setenv("CLOUDFLARE_MODEL", f"{LLAMA},@cf/moonshotai/kimi-k2.6")
    assert load_settings().providers["cloudflare"].models == (LLAMA,)       # FREE_ONLY default
    monkeypatch.setenv("CLOUDFLARE_FREE_ONLY", "false")
    assert "@cf/moonshotai/kimi-k2.6" in load_settings().providers["cloudflare"].models


def test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain(monkeypatch):
    monkeypatch.setenv("MISTRAL_API_KEY", "old")
    monkeypatch.setenv("AI_ROUTE_EVIDENCE_VERIFICATION", "mistral,groq")
    s = load_settings()
    assert "mistral" not in s.providers
    assert s.routes["evidence_verification"] == ["groq"]
    assert all("mistral" not in r for r in s.routes.values())
    monkeypatch.delenv("AI_ROUTE_EVIDENCE_VERIFICATION")
    assert load_settings().routes["evidence_verification"][0] == "cloudflare"   # primary verifier


def test_request_url_auth_and_payload(monkeypatch, tmp_path):
    seen = {}

    def fake_post(url, json=None, headers=None, timeout=None):
        seen.update(url=url, json=json, headers=headers)
        return envelope({"response": '{"ok": true}', "usage": {"prompt_tokens": 100, "completion_tokens": 50}})
    monkeypatch.setattr(httpx, "post", fake_post)
    result = cf(tmp_path).complete(model=LLAMA, system="sys", user="usr", max_tokens=5000)
    assert seen["url"] == f"https://api.cloudflare.com/client/v4/accounts/ACC123/ai/run/{LLAMA}"
    assert seen["headers"]["Authorization"] == "Bearer CFTOKEN"
    assert seen["json"]["messages"][0] == {"role": "system", "content": "sys"}
    assert seen["json"]["max_tokens"] == 800                 # provider cap beats the task limit
    assert result.text == '{"ok": true}' and (result.prompt_tokens, result.output_tokens) == (100, 50)


def test_both_documented_response_shapes_and_reasoning_text_are_handled():
    assert extract_cloudflare_text({"result": {"response": "hello"}}) == "hello"
    assert extract_cloudflare_text({"result": {"response": {"a": 1}}}) == '{"a": 1}'    # JSON mode object
    chat = {"choices": [{"message": {"content": '{"a":1}', "reasoning_content": "secret thoughts"}}]}
    assert extract_cloudflare_text({"result": chat}) == '{"a":1}'                       # with envelope
    assert extract_cloudflare_text(chat) == '{"a":1}'                                   # without envelope
    assert extract_cloudflare_text({"result": {"response": "<think>hmm</think>{\"a\":1}"}}) == '{"a":1}'
    with pytest.raises(ValueError):
        extract_cloudflare_text({"result": {"choices": [{"message": {"content": None, "reasoning_content": "x"}}]}})
    with pytest.raises(ValueError):
        extract_cloudflare_text({"result": None})


@pytest.mark.parametrize("status,code,kind", [
    (429, 3036, "quota_daily"), (429, 3040, "capacity"), (410, 5028, "model_unavailable"),
    (400, 5007, "model_unavailable"), (404, 3042, "model_unavailable"), (403, 5035, "model_unavailable"),
    (403, 5016, "model_unavailable"), (403, 5018, "model_unavailable"), (403, 3023, "auth"),
    (401, None, "auth"), (403, None, "auth"), (408, 3007, "timeout"), (408, 3008, "timeout"),
    (413, 3006, "invalid"), (400, 3003, "invalid"), (402, None, "payment"), (429, None, "quota"),
    (500, None, "unavailable"), (503, 9999, "unavailable"),
])
def test_cloudflare_error_codes_are_distinguished(status, code, kind):
    assert classify_cloudflare_error(status, code) == kind


def test_a_200_response_with_success_false_is_an_error_not_a_result(monkeypatch, tmp_path):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(
        200, json={"success": False, "errors": [{"code": 5028, "message": "deprecated"}], "result": None}))
    with pytest.raises(ProviderError) as err:
        cf(tmp_path).complete(model=QWEN, system="s", user="u", max_tokens=10)
    assert err.value.kind == "model_unavailable"


def test_errors_never_echo_bodies_or_tokens(monkeypatch, tmp_path):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: cf_error(403, None, "CFTOKEN rejected for ACC123"))
    with pytest.raises(ProviderError) as err:
        cf(tmp_path).complete(model=LLAMA, system="s", user="u", max_tokens=10)
    assert "CFTOKEN" not in str(err.value) and "ACC123" not in str(err.value)


def test_daily_limit_3036_is_confirmed_exhaustion_until_the_utc_reset_and_fallback_takes_over(monkeypatch, tmp_path):
    import time
    calls = []
    monkeypatch.setattr(httpx, "post", lambda *a, **k: calls.append(1) or cf_error(429, 3036, "used up"))
    provider = cf(tmp_path)
    groq = Fake("groq", ["g"], lambda *a: OK)
    orch = make_orch([provider, groq])
    res, budget = run(orch, "evidence_verification")
    assert res.ok and res.provider == "groq" and budget.attempts[0]["outcome"] == "quota_daily"
    assert provider.quota_status()["confirmed_exhausted_by_cloudflare"] is True
    assert 3600 * 13 < orch._cooldown["cloudflare"] - time.monotonic() < 3600 * 14 + 5   # 10:00 -> 00:00 UTC
    run(orch, "evidence_verification")
    assert len(calls) == 1                                    # no repeated retries against a dead allowance


def test_preflight_blocks_after_confirmed_exhaustion_even_if_cooldown_state_is_lost(tmp_path):
    provider = cf(tmp_path)
    provider.ledger.mark_exhausted()
    with pytest.raises(ProviderError) as err:
        provider.preflight()
    assert err.value.kind == "quota_daily" and err.value.retry_after > 0
    fresh = Fake("groq", ["g"], lambda *a: OK)
    orch = make_orch([provider, fresh])                        # a fresh orchestrator (e.g. after restart)
    res, budget = run(orch, "evidence_verification")
    assert res.provider == "groq" and budget.requests == 1     # Cloudflare cost no request at all


def test_temporary_capacity_3040_is_not_treated_as_the_daily_limit(monkeypatch, tmp_path):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: cf_error(429, 3040, "busy"))
    provider = cf(tmp_path)
    orch = make_orch([provider, Fake("groq", ["g"], lambda *a: OK)])
    res, budget = run(orch, "evidence_verification")
    assert res.provider == "groq" and budget.attempts[0]["outcome"] == "capacity"
    assert provider.quota_status()["confirmed_exhausted_by_cloudflare"] is False


def test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working(monkeypatch, tmp_path):
    seen = []

    def fake_post(url, **k):
        seen.append(url.rsplit("/ai/run/", 1)[1])
        if QWEN in url:
            return cf_error(410, 5028, "deprecated")
        return envelope({"response": "{}"})
    monkeypatch.setattr(httpx, "post", fake_post)
    provider = cf(tmp_path, models=(QWEN, LLAMA))
    orch = make_orch([provider])
    res, budget = run(orch, "evidence_verification")
    assert res.ok and res.model == LLAMA and [a["outcome"] for a in budget.attempts] == ["model_unavailable", "ok"]
    assert not orch.cooling_down("cloudflare")
    run(orch, "evidence_verification")
    assert seen == [QWEN, LLAMA, LLAMA]                       # the dead model is not retried
    assert QWEN in orch.status()["providers"]["cloudflare"]["models_resting"]


def test_invalid_json_from_cloudflare_falls_back_with_a_controlled_outcome(monkeypatch, tmp_path):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: envelope({"response": "Sure! The chicken looks fine."}))
    orch = make_orch([cf(tmp_path), Fake("groq", ["g"], lambda *a: OK)])
    res, budget = run(orch, "evidence_verification")
    assert res.provider == "groq" and budget.attempts[0]["outcome"] == "invalid"


def test_timeouts_and_network_errors_fall_back(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(httpx, "post", boom)
    orch = make_orch([cf(tmp_path), Fake("groq", ["g"], lambda *a: OK)])
    res, budget = run(orch, "evidence_verification")
    assert res.provider == "groq" and budget.attempts[0]["outcome"] == "unavailable"


def test_text_only_cloudflare_is_never_asked_to_look_at_an_image(tmp_path):
    provider = cf(tmp_path)                                    # no CLOUDFLARE_VISION_MODEL
    assert provider.supports(True) is False
    with pytest.raises(ProviderError) as err:
        provider.complete(model=LLAMA, system="s", user="u", max_tokens=5, images=[b"x"])
    assert err.value.kind == "unsupported"
    orch = make_orch([provider, Fake("openrouter", ["r"], lambda *a: OK, vision=["rv"])])
    res, _ = run(orch, "visual_verification", images=[b"img"])
    assert res.provider == "openrouter"


def test_an_explicitly_configured_cloudflare_vision_model_receives_the_image(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(httpx, "post", lambda url, json=None, **k: seen.update(json=json) or envelope({"response": "{}"}))
    provider = cf(tmp_path, vision=(LLAMA,))
    provider.complete(model=LLAMA, system="s", user="u", max_tokens=5, images=[b"\xff\xd8x"])
    assert seen["json"]["messages"][1]["content"][1]["image_url"]["url"].startswith("data:image/jpeg;base64,")


# --- neuron ledger -------------------------------------------------------------------------

def test_estimates_use_published_rates_where_known_and_never_invent_rates():
    neurons, basis = NeuronLedger.estimate(QWEN, 1_000_000, 0)
    assert neurons == 4625 and basis == "published"
    neurons, basis = NeuronLedger.estimate(LLAMA, 1000, 1000)
    assert basis == "derived" and 60 < neurons < 70             # ~(4455 + 61454) / 1000
    assert NeuronLedger.estimate("@cf/some/unknown-model", 1000, 1000) == (None, None)
    assert NeuronLedger.estimate(QWEN, None, 10) == (None, None)  # usage not reported -> no estimate


def test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc(tmp_path):
    clock = Clock("2026-12-11T23:00:00+00:00")
    ledger = NeuronLedger(str(tmp_path / "u.json"), budget=100, margin=20, now=clock)
    ledger.preflight()
    ledger.record(QWEN, 0, 2_700)                              # ~82 neurons >= 100 - 20
    with pytest.raises(ProviderError) as err:
        ledger.preflight()
    assert err.value.kind == "quota_daily" and err.value.retry_after == 3600
    clock.t = datetime(2026, 12, 12, 0, 0, 1, tzinfo=timezone.utc)
    ledger.preflight()                                          # new UTC day: allowance reset
    assert ledger.snapshot()["estimated_neurons_today"] == 0


def test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(tmp_path):
    path = str(tmp_path / "u.json")
    clock = Clock()
    first = NeuronLedger(path, 10000, 1000, clock)
    first.record(LLAMA, 1000, 100)
    first.record("@cf/some/unknown-model", 10, 10)
    second = NeuronLedger(path, 10000, 1000, clock)             # e.g. after a restart
    snap = second.snapshot()
    assert snap["requests_today"] == 2 and snap["requests_without_estimate"] == 1
    assert snap["estimated_neurons_today"] > 0 and "Estimates only" in snap["note"]
    clock.t = datetime(2026, 12, 12, 1, 0, tzinfo=timezone.utc)
    assert NeuronLedger(path, 10000, 1000, clock).snapshot()["requests_today"] == 0


def test_usage_trace_marks_neurons_as_estimates_and_status_hides_credentials(monkeypatch, tmp_path):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: envelope(
        {"response": "{}", "usage": {"prompt_tokens": 1000, "completion_tokens": 200}}))
    orch = make_orch([cf(tmp_path)])
    _, budget = run(orch, "evidence_verification")
    task = budget.summary()["by_task"]["evidence_verification"]
    assert task["estimated_neurons"] > 0
    status = json.dumps(orch.status())
    assert "CFTOKEN" not in status and "ACC123" not in status
    quota = orch.status()["providers"]["cloudflare"]["quota"]
    assert quota["requests_today"] == 1 and quota["daily_budget_neurons"] == 10000


def test_disabled_or_unconfigured_cloudflare_leaves_the_other_providers_working(tmp_path):
    cfg = ProviderConfig("cloudflare", True, "", models=(LLAMA,), account_id="", base_url="x")
    off = CloudflareProvider(cfg, NeuronLedger(str(tmp_path / "u.json"), 1, 0))
    groq = Fake("groq", ["g"], lambda *a: OK)
    res, _ = run(make_orch([off, groq]), "evidence_verification")
    assert res.ok and res.provider == "groq"
