"""Provider failures must be explainable (kind + HTTP status) without ever logging a credential or a response body."""
import logging

import pytest

from ai.providers_errors import failure_kind


class Err(Exception):
    def __init__(self, message="boom", **attrs):
        super().__init__(message)
        for k, v in attrs.items():
            setattr(self, k, v)


class ConnectError(Exception):
    pass


class ReadTimeout(Exception):
    pass


@pytest.mark.parametrize("exc, expected", [
    (Err(code=401), ("auth", 401)),                         # google-genai ClientError (dead key / disabled service account)
    (Err(status_code=401), ("auth", 401)),                  # openai SDK AuthenticationError (OpenRouter "User not found")
    (Err(status_code=403), ("auth", 403)),
    (Err(status_code=402), ("payment", 402)),
    (Err(status_code=429), ("quota", 429)),
    (Err(status_code=404), ("model_unavailable", 404)),     # delisted model id
    (Err(code=410), ("model_unavailable", 410)),
    (Err(status_code=400), ("unsupported", 400)),
    (Err(code=503), ("unavailable", 503)),
    (Err(response=Err(status_code=502)), ("unavailable", 502)),   # httpx-style, status only on .response
    (ReadTimeout("x"), ("timeout", None)),
    (ConnectError("x"), ("unavailable", None)),
    (ValueError("x"), ("error", None)),
])
def test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(exc, expected):
    assert failure_kind(exc) == expected


def test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(monkeypatch, caplog):
    from utils import chicken_verifier as cv
    from utils import gemini_image_counter as gc
    secret = "AQ.Zz9SECRETSECRETSECRETSECRET"

    class Models:
        def generate_content(self, **kwargs):
            raise Err(f"API key {secret} rejected: UNAUTHENTICATED", code=401)

    class Client:
        models = Models()

    monkeypatch.setattr(gc, "client", Client())
    monkeypatch.setattr("utils.openrouter_vision.OPENROUTER_API_KEY", None)   # no fallback: isolate the Gemini step
    with caplog.at_level(logging.WARNING, logger=cv.logger.name):
        assert cv._ask_models(b"\xff\xd8\xff", "q", lambda text: None) is None
    text = caplog.text
    assert "auth" in text and "401" in text and "GEMINI_API_KEY" in text
    assert secret not in text and "UNAUTHENTICATED" not in text          # neither the key nor the response body


# ------------------------------------------------------------------ scripts/check_ai_providers.py (key safety)
def _tool():
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    import check_ai_providers
    return check_ai_providers


def test_the_diagnostic_never_prints_a_configured_key_or_anything_shaped_like_one(monkeypatch):
    tool = _tool()
    monkeypatch.setenv("GROQ_API_KEY", "customformat-0123456789-abcdef")             # exact-value redaction, any format
    out = tool.sanitize("401 for customformat-0123456789-abcdef; also AQ.FAKEFAKEFAKEFAKE1 and sk-or-v1-fakefakefake22 and cfut_FAKEFAKEFAKE333")
    assert "customformat" not in out and "FAKEFAKEFAKEFAKE1" not in out and "fakefakefake22" not in out and "FAKEFAKEFAKE333" not in out
    assert "<GROQ_API_KEY>" in out


def test_the_diagnostic_export_drops_raw_response_bodies():
    tool = _tool()
    body = '{"data":{"label":"masked-key-label-fake"}}'                              # providers can echo a masked key label
    report = [{"provider": "x", "env": "X", "configured": True, "note": None,
               "auth": {"kind": "ok", "text": body}, "text": {"kind": "ok", "text": body}, "vision": [{"kind": "ok", "text": body}]}]
    exported = tool._without_bodies(report)
    assert "masked-key-label" not in str(exported) and exported[0]["auth"]["kind"] == "ok"


@pytest.mark.parametrize("status, message, expected", [
    (401, "User not found.", "auth"),
    (401, "UNAUTHENTICATED ACCOUNT_STATE_INVALID The bound service account is deleted or disabled", "auth"),
    (402, "", "payment"),
    (429, "free-models-per-day limit reached", "quota"),
    (429, "temporarily rate-limited upstream", "rate_limit"),
    (404, "No endpoints found for model", "model"),
    (403, "5016 AiError: Model Agreement: you must submit the prompt 'agree'", "license"),
    (400, "image input is not supported by this model", "input"),
    (503, "overloaded", "outage"),
    (200, "", "ok"),
])
def test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage(status, message, expected):
    assert _tool().classify(status, message) == expected
