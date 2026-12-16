"""Provider adapters: one request, one model, normalised result and errors.

Adapters know nothing about poultry. They send a system+user prompt (optionally
images) and return text plus token usage as reported by the provider; usage is
None when a provider does not report it, never an invented number.
"""
from __future__ import annotations

import base64
import json
import os
import re
import time
from dataclasses import dataclass

import httpx

from ai.config import ProviderConfig
from ai.providers_errors import PROVIDER_LEVEL_FAILURES, ProviderError  # noqa: F401  (re-exported)
from ai.quota import NeuronLedger


@dataclass
class ProviderResult:
    text: str
    model: str
    prompt_tokens: int | None
    output_tokens: int | None
    duration_ms: int
    estimated_neurons: float | None = None   # Cloudflare only; an ESTIMATE, None when unknown


def _mime(image: bytes) -> str:
    return "image/png" if image.startswith(b"\x89PNG\r\n\x1a\n") else "image/jpeg"


def _data_url(image: bytes) -> str:
    return f"data:{_mime(image)};base64,{base64.b64encode(image).decode()}"


def _retry_after(response) -> float | None:
    try:
        return float(response.headers.get("retry-after", ""))
    except ValueError:
        return None


class Provider:
    """Base adapter. Subclasses implement `_send`."""

    def __init__(self, config: ProviderConfig):
        self.config = config
        self.name = config.name

    def available(self) -> bool:
        return self.config.usable

    def models_for(self, vision: bool) -> list[str]:
        return list(self.config.vision_models if vision else self.config.models)

    def supports(self, vision: bool) -> bool:
        return self.available() and bool(self.models_for(vision))

    def preflight(self) -> None:
        """Raise ProviderError before spending a request when the provider is known to be exhausted."""

    def quota_status(self) -> dict:
        return {}

    def _account(self, model: str, prompt_tokens, output_tokens) -> float | None:
        return None

    def complete(self, *, model: str, system: str, user: str, max_tokens: int,
                 images: list[bytes] | None = None) -> ProviderResult:
        if images and model not in self.models_for(True):
            # A text-only model must never be handed an image task.
            raise ProviderError("unsupported", f"{model} is not configured for vision")
        started = time.monotonic()
        text, prompt_tokens, output_tokens = self._send(model, system, user, max_tokens, images or [])
        neurons = self._account(model, prompt_tokens, output_tokens)
        return ProviderResult(text, model, prompt_tokens, output_tokens,
                              int((time.monotonic() - started) * 1000), neurons)

    def _send(self, model, system, user, max_tokens, images):  # pragma: no cover - abstract
        raise NotImplementedError


class ChatCompletionsProvider(Provider):
    """Groq and OpenRouter expose POST /chat/completions with Bearer auth."""

    def _send(self, model, system, user, max_tokens, images):
        content: list | str = user
        if images:
            content = [{"type": "text", "text": user}] + [
                {"type": "image_url", "image_url": {"url": _data_url(img)}} for img in images]
        payload = {
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": content}],
            "temperature": 0.1,
            "max_tokens": max_tokens,
        }
        if self.config.json_mode:
            payload["response_format"] = {"type": "json_object"}
        if self.config.extra_body_json:
            payload.update(json.loads(self.config.extra_body_json))
        try:
            response = httpx.post(
                self.config.base_url, json=payload, timeout=self.config.timeout_s,
                headers={"Authorization": f"Bearer {self.config.api_key}",
                         "Content-Type": "application/json"})
        except httpx.TimeoutException as exc:
            raise ProviderError("timeout", type(exc).__name__) from exc
        except httpx.HTTPError as exc:
            raise ProviderError("unavailable", type(exc).__name__) from exc

        status = response.status_code
        if status != 200:
            kind = ("auth" if status in (401, 403) else "payment" if status == 402
                    else ("quota_daily" if _daily_quota(response) else "quota") if status == 429 else "timeout" if status == 408
                    else "model_unavailable" if status in (404, 410)
                    else "unavailable")
            raise ProviderError(kind, f"HTTP {status}", _retry_after(response))  # body not echoed
        try:
            body = response.json()
            text = body["choices"][0]["message"]["content"] or ""
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ProviderError("invalid", "malformed response") from exc
        usage = body.get("usage") or {}
        return text, usage.get("prompt_tokens"), usage.get("completion_tokens")


_DAILY_TOKENS = ("perday", "per_day", "per day", "per-day", "daily", "free-models-per-day")


def _daily_quota(response) -> bool:
    """429 body mentions a DAILY cap (OpenRouter 'free-models-per-day'). Classification only: the body is never logged."""
    try:
        text = response.text.lower()[:800]
    except Exception:  # noqa: BLE001
        return False
    return any(t in text for t in _DAILY_TOKENS)


# ---- Cloudflare Workers AI --------------------------------------------------------------------

# Cloudflare error codes (https://developers.cloudflare.com/workers-ai/platform/errors/)
_CF_DAILY_LIMIT = 3036           # 429: daily free allocation of 10,000 neurons used up
_CF_CAPACITY = 3040              # 429: capacity temporarily exceeded
_CF_MODEL_UNAVAILABLE = {5007, 3042, 5028, 5035, 5016, 5018, 3041}
#   5007 no such model/task, 3042 invalid model name, 5028 deprecated (410), 5035 needs Workers Paid,
#   5016 model terms not accepted, 5018/3041 account not allowed to use this model
_CF_AUTH = {3023}                # account blocked
_CF_TIMEOUT = {3007, 3008}
_CF_INVALID = {3003, 3006, 5004}


def classify_cloudflare_error(status: int, code: int | None) -> str:
    """Map an HTTP status + Cloudflare error code onto our normalised kinds."""
    if code == _CF_DAILY_LIMIT:
        return "quota_daily"
    if code == _CF_CAPACITY:
        return "capacity"
    if code in _CF_MODEL_UNAVAILABLE:
        return "model_unavailable"
    if code in _CF_AUTH or status in (401, 403):
        return "auth"
    if code in _CF_TIMEOUT or status == 408:
        return "timeout"
    if code in _CF_INVALID or status in (400, 413):
        return "invalid"
    if status == 402:
        return "payment"
    if status == 429:
        return "quota"
    if status in (404, 410):
        return "model_unavailable"
    return "unavailable"


_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)


def extract_cloudflare_text(body) -> str:
    """Pull the model text out of either documented shape.

    Workers AI documents `result.response` (task schema) and an OpenAI-style chat completion
    (`choices[0].message.content`), the latter with or without the `result` envelope. Reasoning text
    (`reasoning_content`, `<think>` blocks) is never used as the answer.
    """
    if not isinstance(body, dict):
        raise ValueError("body is not an object")
    result = body.get("result", body)
    if not isinstance(result, dict):
        raise ValueError("result is not an object")
    if "response" in result:
        value = result["response"]
        if isinstance(value, (dict, list)):
            import json
            return json.dumps(value)
        return _THINK.sub("", str(value or "")).strip()
    choices = result.get("choices")
    if isinstance(choices, list) and choices:
        content = (choices[0].get("message") or {}).get("content")
        if isinstance(content, str):
            return _THINK.sub("", content).strip()
    raise ValueError("no text in response")


class CloudflareProvider(Provider):
    """Cloudflare Workers AI REST API: POST /accounts/{id}/ai/run/{model}, Bearer token."""

    def __init__(self, config: ProviderConfig, ledger: NeuronLedger | None = None):
        super().__init__(config)
        self.ledger = ledger or NeuronLedger(config.usage_file, config.daily_neuron_budget,
                                             config.neuron_safety_margin)

    def preflight(self):
        self.ledger.preflight()

    def quota_status(self) -> dict:
        return self.ledger.snapshot()

    def _account(self, model, prompt_tokens, output_tokens):
        return self.ledger.record(model, prompt_tokens, output_tokens)

    def _url(self, model: str) -> str:
        return f"{self.config.base_url}/{self.config.account_id}/ai/run/{model}"

    def _send(self, model, system, user, max_tokens, images):
        content: list | str = user
        if images:   # image input schema is model specific and unverified: opt-in via CLOUDFLARE_VISION_MODEL
            content = [{"type": "text", "text": user}] + [
                {"type": "image_url", "image_url": {"url": _data_url(img)}} for img in images]
        cap = self.config.max_output_tokens
        payload = {
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": content}],
            "max_tokens": min(max_tokens, cap) if cap else max_tokens,
            "temperature": 0.1,
        }
        try:
            response = httpx.post(self._url(model), json=payload, timeout=self.config.timeout_s,
                                  headers={"Authorization": f"Bearer {self.config.api_key}",
                                           "Content-Type": "application/json"})
        except httpx.TimeoutException as exc:
            raise ProviderError("timeout", type(exc).__name__) from exc
        except httpx.HTTPError as exc:
            raise ProviderError("unavailable", type(exc).__name__) from exc

        try:
            body = response.json()
        except ValueError:
            body = None
        code = None
        errors = body.get("errors") if isinstance(body, dict) else None
        if errors and isinstance(errors, list) and isinstance(errors[0], dict):
            code = errors[0].get("code")
        failed = response.status_code != 200 or (isinstance(body, dict) and body.get("success") is False)
        if failed:
            kind = classify_cloudflare_error(response.status_code, code if isinstance(code, int) else None)
            retry = None
            if kind == "quota_daily":
                self.ledger.mark_exhausted()          # Cloudflare's own answer is authoritative
                retry = self.ledger.seconds_to_reset()
            elif kind == "capacity":
                retry = _retry_after(response)
            raise ProviderError(kind, f"HTTP {response.status_code} code {code}", retry)  # body not echoed

        try:
            text = extract_cloudflare_text(body)
        except ValueError as exc:
            raise ProviderError("invalid", "malformed response") from exc
        usage = ((body.get("result") if isinstance(body.get("result"), dict) else body) or {}).get("usage") or {}
        return text, usage.get("prompt_tokens"), usage.get("completion_tokens")


class GeminiTextProvider(Provider):
    """Text-only Gemini use for review tasks. Vision observation stays in utils.health_observation."""

    _client = None

    def _send(self, model, system, user, max_tokens, images):
        if images:
            raise ProviderError("unsupported", "image tasks run in the observation module")
        try:
            from google import genai
            from google.genai import types
            if GeminiTextProvider._client is None:
                GeminiTextProvider._client = genai.Client(
                    api_key=os.getenv("GEMINI_API_KEY"),
                    http_options=types.HttpOptions(timeout=int(self.config.timeout_s * 1000)))
            response = GeminiTextProvider._client.models.generate_content(
                model=model, contents=user,
                config=types.GenerateContentConfig(
                    system_instruction=system, response_mime_type="application/json",
                    temperature=0.1, max_output_tokens=max_tokens))
            meta = getattr(response, "usage_metadata", None)
            return (response.text or "", getattr(meta, "prompt_token_count", None),
                    getattr(meta, "candidates_token_count", None))
        except ProviderError:
            raise
        except Exception as exc:  # SDK errors: classify by text, never echo the message
            name = type(exc).__name__.lower() + " " + str(exc).lower()[:200]
            kind = (("quota_daily" if any(t in name for t in _DAILY_TOKENS) else "quota")
                    if "429" in name or "quota" in name or "resource" in name
                    else "auth" if "401" in name or "403" in name or "api key" in name
                    else "timeout" if "timeout" in name or "deadline" in name
                    else "unavailable")
            raise ProviderError(kind, type(exc).__name__) from exc


def build_providers(configs: dict[str, ProviderConfig]) -> dict[str, Provider]:
    def make(name, cfg):
        if name == "gemini":
            return GeminiTextProvider(cfg)
        if name == "cloudflare":
            return CloudflareProvider(cfg)
        return ChatCompletionsProvider(cfg)
    return {name: make(name, cfg) for name, cfg in configs.items()}
