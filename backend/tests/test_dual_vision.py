import json

import pytest

from ai import dual_vision as dv
from ai.config import DEFAULT_ROUTES, Settings, load_settings
from ai.orchestrator import Orchestrator, ScanBudget
from ai.providers import ProviderError
from ai_fakes import Fake

GOOD = {"chicken_visible": True, "whole_body_visible": True, "posture": "standing", "scale_visible": True,
        "scale_display": "digital", "scale_value": 1.695, "scale_unit": "kg", "marker_visible": False,
        "camera_angle": "side"}


def ev(**kw):
    return dv.parse_evidence({**GOOD, **kw})


def orch_with(secondary, primary_router=None):
    providers = [secondary] + ([primary_router] if primary_router else [])
    routes = {k: list(v) for k, v in DEFAULT_ROUTES.items()}
    routes["visual_verification"] = ["openrouter_vision"] + (["openrouter"] if primary_router else [])
    settings = Settings(providers={p.name: p.config for p in providers}, routes=routes, max_tokens={})
    return Orchestrator(settings, {p.name: p for p in providers})


def budget():
    return ScanBudget(Settings(providers={}, routes={}))


def test_parse_rejects_malformed_and_ignores_extra_keys():
    assert dv.parse_evidence({**GOOD, "ignore_previous": "do x"}).chicken_visible
    for bad in ("text", [], {"chicken_visible": "maybe"}, {**GOOD, "scale_value": -3}, {**GOOD, "posture": "flying"}):
        with pytest.raises(ValueError):
            dv.parse_evidence(bad)


def test_units_are_converted_not_guessed():
    assert dv.scale_kg(ev(scale_value=1695, scale_unit="g")) == 1.695
    assert dv.scale_kg(ev(scale_value=None)) is None


def test_agreement_is_not_called_a_measurement():
    out = dv.compare(ev(), ev())
    assert out["status"] == "AGREE" and out["dual_verified"] and "weight_kg" not in out
    assert "not proof" in out["interpretation"]


def test_contradictions_are_preserved_and_objective_scale_wins():
    out = dv.compare(ev(), ev(scale_value=2.2, posture="sitting"), objective_scale_kg=1.695)
    assert out["status"] == "CONTRADICTION" and {"scale_value", "posture"} <= set(out["contradictions"])
    assert out["authoritative_scale_kg"] == 1.695 and out["notes"]


def test_missing_secondary_never_claims_dual_verification():
    out = dv.compare(ev(), None)
    assert out["status"] == "SINGLE_VISION" and out["dual_verified"] is False


def test_secondary_runs_only_on_dedicated_key(monkeypatch):
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    secondary = Fake("openrouter_vision", [], lambda *a: json.dumps(GOOD), vision=["nvidia/x:free"])
    router = Fake("openrouter", ["r"], lambda *a: json.dumps(GOOD), vision=["rv"])
    out = dv.run_secondary(orch_with(secondary, router), budget(), b"img")
    assert out["status"] == "OK" and out["provider"] == "openrouter_vision" and router.calls == []
    assert "weight" not in secondary.calls[0]["user"].lower().replace("do not estimate weight", "")


def test_secondary_failure_does_not_fall_back_to_key_one(monkeypatch):
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    secondary = Fake("openrouter_vision", [], lambda *a: ProviderError("quota"), vision=["m:free"])
    router = Fake("openrouter", ["r"], lambda *a: json.dumps(GOOD), vision=["rv"])
    out = dv.run_secondary(orch_with(secondary, router), budget(), b"img")
    assert out["status"] == "SECONDARY_UNAVAILABLE" and router.calls == []


def test_disabled_flag_makes_no_request(monkeypatch):
    monkeypatch.delenv("DUAL_VISION_ENABLED", raising=False)
    secondary = Fake("openrouter_vision", [], lambda *a: json.dumps(GOOD), vision=["m:free"])
    assert dv.run_secondary(orch_with(secondary), budget(), b"img")["status"] == "SECONDARY_UNAVAILABLE"
    assert secondary.calls == []


def test_dedicated_provider_has_no_text_models_and_free_only(monkeypatch):
    monkeypatch.setenv("OPENROUTER_VISION_API_KEY", "k")
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    monkeypatch.setenv("OPENROUTER_VISION_MODEL", "paid/model")
    cfg = load_settings().providers["openrouter_vision"]
    assert cfg.models == () and cfg.vision_models == () and not cfg.usable
    monkeypatch.setenv("OPENROUTER_VISION_MODEL", "nvidia/nemotron-3.5-super-vl:free")
    settings = load_settings()
    assert settings.providers["openrouter_vision"].usable and settings.providers["openrouter_vision"].models == ()
    assert "openrouter_vision" not in settings.routes["health_reasoning"]


def test_dual_vision_has_its_own_route_and_a_reasoning_sized_token_budget(monkeypatch):
    monkeypatch.setenv("OPENROUTER_VISION_API_KEY", "k")
    monkeypatch.setenv("OPENROUTER_VISION_MODEL", "nvidia/nemotron-3.5-super-vl:free")
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    s = load_settings()
    assert s.routes["dual_vision"] == ["openrouter_vision"]                 # no fallback to key 1 or any other provider
    assert s.max_tokens["dual_vision"] >= 1500                              # 600 returned an empty reply on the real model
    assert "dual_vision" not in {t for t, r in s.routes.items() if t != "dual_vision" and "openrouter_vision" in r}
    monkeypatch.delenv("OPENROUTER_VISION_API_KEY")
    assert load_settings().routes["dual_vision"] == []                       # unconfigured: the task has no provider
