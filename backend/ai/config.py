"""Environment-driven configuration for providers, routes and budgets.

Read at call time (not import time) so deployments can change env vars and tests
can inject settings. Secrets live only in the environment; nothing here is ever
returned to a client.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

TASKS = ("visual_observation", "health_reasoning", "evidence_verification",
         "visual_verification", "advanced_analysis", "dual_vision")

# Task -> ordered provider preference. Python-only tasks (weight, oil, market
# readiness) deliberately have no entry: they have no generative-AI fallback.
DEFAULT_ROUTES = {
    "visual_observation": ["gemini", "openrouter", "groq", "cloudflare"],
    "health_reasoning": ["groq", "cloudflare", "openrouter", "gemini"],
    "evidence_verification": ["cloudflare", "groq", "openrouter", "gemini"],
    "visual_verification": ["openrouter", "cloudflare"],
    "advanced_analysis": ["openrouter", "cloudflare", "groq", "gemini"],
    # Independent evidence check: ONLY the dedicated vision key (never key 1, never a silent substitute).
    "dual_vision": ["openrouter_vision"],
}

DEFAULT_OPENROUTER_MODELS = "google/gemma-4-31b-it:free,inclusionai/ling-3.2-flash:free"

# Cloudflare's docs list @cf/qwen/qwen3-30b-a3b-fp8 as DEPRECATED (error 5028, HTTP 410) since
# 2026-11-20, so it is not a default. Ids below come from Cloudflare's pricing page; availability is
# still confirmed at run time (a model that errors as deprecated/unknown is skipped for 24 hours).
DEFAULT_CLOUDFLARE_MODELS = ("@cf/meta/llama-3.2-11b-vision-instruct,"
                             "@cf/mistralai/mistral-small-3.1-24b-instruct")
# Models Cloudflare documents as requiring a paid plan / prepaid credits. Dropped when FREE_ONLY.
CLOUDFLARE_PAID_ONLY = {
    "@cf/moonshotai/kimi-k2.6", "@cf/moonshotai/kimi-k2.7-code", "@cf/zai-org/glm-5.2",
    "@cf/zai-org/glm-5.3", "@cf/zai-org/glm-5.3-flash", "@cf/deepseek-ai/deepseek-v4-flash-0731",
    "@cf/deepseek-ai/deepseek-v4.1-flash-1017", "@cf/deepseek-ai/deepseek-v4-pro-0813",
    "@cf/thinkingmachines/inkling-2-small",
}


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def _flag(name: str, default: bool = False) -> bool:
    value = _env(name)
    return default if value == "" else value.lower() in ("1", "true", "yes", "on")


def _int(name: str, default: int) -> int:
    try:
        return int(_env(name) or default)
    except ValueError:
        return default


def _csv(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in (_env(name) or default).split(",") if item.strip()]


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    enabled: bool
    api_key: str = field(default="", repr=False)  # never printed
    models: tuple[str, ...] = ()          # text-capable models, in preference order
    vision_models: tuple[str, ...] = ()   # models validated for image input (explicit opt-in)
    timeout_s: float = 25.0
    base_url: str = ""
    json_mode: bool = False
    account_id: str | None = None         # None = provider needs no account id; "" = required, missing
    max_output_tokens: int = 0            # provider-level output cap (0 = use the task's limit)
    daily_neuron_budget: int = 0
    neuron_safety_margin: int = 0
    usage_file: str = ""
    extra_body_json: str = ""          # optional JSON object merged into a chat-completions request (e.g. OpenRouter reasoning controls)

    @property
    def usable(self) -> bool:
        return bool(self.enabled and self.api_key and (self.account_id is None or self.account_id)
                    and (self.models or self.vision_models))


@dataclass(frozen=True)
class Settings:
    providers: dict[str, ProviderConfig]
    routes: dict[str, list[str]]
    agents_enabled: bool = True
    max_requests_per_scan: int = 6      # extra review/verification requests (observation excluded)
    max_attempts_per_task: int = 3      # fallback attempts for ONE task
    max_visual_rechecks: int = 2
    chunk_size: int = 6                 # chickens per review request
    scan_time_budget_s: float = 45.0
    max_parallel: int = 3               # concurrent independent provider calls per scan
    cooldown_s: int = 60
    long_cooldown_s: int = 3600         # payment/auth failures: retrying every scan only wastes requests
    model_cooldown_s: int = 86400       # deprecated / unknown / paid-only model: skip for a day
    max_tokens: dict[str, int] = field(default_factory=dict)


def load_settings() -> Settings:
    openrouter_models = [m for m in _csv("OPENROUTER_VISION_MODELS", DEFAULT_OPENROUTER_MODELS)
                         if m.endswith(":free")]  # never silently use a paid OpenRouter model
    cf_token, cf_account = _env("CLOUDFLARE_API_TOKEN"), _env("CLOUDFLARE_ACCOUNT_ID")
    cf_models = _csv("CLOUDFLARE_MODEL", DEFAULT_CLOUDFLARE_MODELS)
    cf_vision = _csv("CLOUDFLARE_VISION_MODEL")   # explicit opt-in: no image support is assumed
    if _flag("CLOUDFLARE_FREE_ONLY", True):
        cf_models = [m for m in cf_models if m not in CLOUDFLARE_PAID_ONLY]
        cf_vision = [m for m in cf_vision if m not in CLOUDFLARE_PAID_ONLY]
    providers = {
        "gemini": ProviderConfig(
            "gemini", True, _env("GEMINI_API_KEY"),
            models=tuple(_csv("GEMINI_REASONING_MODELS", "gemini-2.5-flash-lite,gemini-2.5-flash")),
            vision_models=("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3-flash-preview"),
            timeout_s=float(_int("GEMINI_TIMEOUT_S", 25))),
        "groq": ProviderConfig(
            "groq", _flag("GROQ_ENABLED", True), _env("GROQ_API_KEY"),
            models=tuple(_csv("GROQ_REASONING_MODELS", "openai/gpt-oss-120b,openai/gpt-oss-20b")),
            vision_models=tuple(_csv("GROQ_VISION_MODELS")),
            timeout_s=float(_int("GROQ_TIMEOUT_S", 25)),
            base_url="https://api.groq.com/openai/v1/chat/completions", json_mode=False),
        # Cloudflare Workers AI: needs BOTH an account id and an API token. Enabled automatically when
        # both exist; CLOUDFLARE_AI_ENABLED=false switches it off. Text-only unless a vision model is set.
        "cloudflare": ProviderConfig(
            "cloudflare", _flag("CLOUDFLARE_AI_ENABLED", bool(cf_token and cf_account)), cf_token,
            models=tuple(cf_models), vision_models=tuple(cf_vision),
            timeout_s=float(_int("CLOUDFLARE_TIMEOUT_SECONDS", 30)),
            base_url="https://api.cloudflare.com/client/v4/accounts", account_id=cf_account,
            max_output_tokens=_int("CLOUDFLARE_MAX_OUTPUT_TOKENS", 800),
            daily_neuron_budget=_int("CLOUDFLARE_DAILY_NEURON_BUDGET", 10000),
            neuron_safety_margin=_int("CLOUDFLARE_NEURON_SAFETY_MARGIN", 1000),
            usage_file=_env("CLOUDFLARE_USAGE_FILE", os.path.join("static", "cache", "cloudflare_usage.json"))),
        "openrouter": ProviderConfig(
            "openrouter", _flag("OPENROUTER_ENABLED", True), _env("OPENROUTER_API_KEY"),
            models=tuple(openrouter_models), vision_models=tuple(openrouter_models),
            timeout_s=float(_int("OPENROUTER_TIMEOUT_S", 30)),
            base_url="https://openrouter.ai/api/v1/chat/completions", json_mode=False),
    }
    # Dedicated second OpenRouter key, used ONLY for secondary vision verification. It never serves
    # text tasks and key 1 never serves it as a hidden substitute. Off unless DUAL_VISION_ENABLED.
    # Both keys may share one account-level free quota, so this does not double the allowance.
    vision_models = [m for m in _csv("OPENROUTER_VISION_MODEL")
                     if m.endswith(":free") or not _flag("OPENROUTER_VISION_FREE_ONLY", True)]
    providers["openrouter_vision"] = ProviderConfig(
        "openrouter_vision", _flag("DUAL_VISION_ENABLED", False), _env("OPENROUTER_VISION_API_KEY"),
        models=(), vision_models=tuple(vision_models),   # no text models: cannot be picked for text tasks
        timeout_s=float(_int("OPENROUTER_VISION_TIMEOUT_S", 30)),
        base_url="https://openrouter.ai/api/v1/chat/completions", json_mode=False)
    routes = {}
    for task, default in DEFAULT_ROUTES.items():
        override = _csv(f"AI_ROUTE_{task.upper()}")
        if task == "dual_vision" and not providers["openrouter_vision"].usable:
            default = []
        routes[task] = [p for p in (override or default) if p in providers]  # unknown (e.g. old mistral) dropped
    return Settings(
        providers=providers,
        routes=routes,
        agents_enabled=_flag("AI_AGENTS_ENABLED", True),
        max_requests_per_scan=_int("AI_MAX_REQUESTS_PER_SCAN", 6),
        max_attempts_per_task=_int("AI_MAX_ATTEMPTS_PER_TASK", 3),
        max_visual_rechecks=_int("AI_MAX_VISUAL_RECHECKS", 2),
        chunk_size=max(1, _int("AI_REVIEW_CHUNK_SIZE", 6)),
        scan_time_budget_s=float(_int("AI_SCAN_TIME_BUDGET_S", 45)),
        max_parallel=max(1, _int("AI_MAX_PARALLEL", 3)),
        cooldown_s=_int("AI_PROVIDER_COOLDOWN_S", 60),
        long_cooldown_s=_int("AI_PROVIDER_LONG_COOLDOWN_S", 3600),
        model_cooldown_s=_int("AI_MODEL_COOLDOWN_S", 86400),
        max_tokens={
            "health_reasoning": _int("AI_MAX_TOKENS_REASONING", 1200),
            "evidence_verification": _int("AI_MAX_TOKENS_VERIFICATION", 1000),
            "advanced_analysis": _int("AI_MAX_TOKENS_ADVANCED", 1000),
            "visual_verification": _int("AI_MAX_TOKENS_VISUAL", 600),
            # Reasoning vision models spend ~1.2k tokens thinking before answering; 600 returns an empty reply.
            "dual_vision": _int("AI_MAX_TOKENS_DUAL_VISION", 2500),
            "visual_observation": _int("AI_MAX_TOKENS_OBSERVATION", 1800),
        },
    )
