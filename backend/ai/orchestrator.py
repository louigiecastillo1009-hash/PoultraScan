"""Deterministic AI orchestrator: no model is ever asked how to route.

For a task it builds an ordered candidate list from the configured route, drops
candidates that lack the required capability, are cooling down, are in the
caller's `avoid` set (so a verifier is never the reasoner's own model) or would
exceed the budget, then tries them in order. Each attempt is bounded, validated
and recorded. Failed tasks are reported, never guessed.
"""
from __future__ import annotations

import json
import logging
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Callable

from ai.config import Settings, load_settings
from ai.providers import Provider, build_providers
from ai.providers_errors import PROVIDER_LEVEL_FAILURES, ProviderError
from ai.resilience import breaker, classify

logger = logging.getLogger("ai.orchestrator")


class ScanBudget:
    """Per-scan limits shared by every task of one scan."""

    def __init__(self, settings: Settings, scan_id=None):
        self.settings = settings
        self.scan_id = scan_id
        self.requests = 0
        self.started = time.monotonic()
        self.attempts: list[dict] = []   # usage trace, one entry per provider request
        self._lock = threading.Lock()    # chunks of one stage may run concurrently

    def allows(self) -> bool:
        return (self.requests < self.settings.max_requests_per_scan
                and time.monotonic() - self.started < self.settings.scan_time_budget_s)

    def reserve(self) -> bool:
        """Atomically check the limits and take one request slot."""
        with self._lock:
            if not self.allows():
                return False
            self.requests += 1
            return True

    def summary(self) -> dict:
        by_task: dict[str, dict] = {}
        for a in self.attempts:
            t = by_task.setdefault(a["task"], {"requests": 0, "failed": 0, "prompt_tokens": 0,
                                               "output_tokens": 0, "tokens_reported": True})
            t["requests"] += 1
            t["failed"] += a["outcome"] != "ok"
            if a["prompt_tokens"] is None and a["output_tokens"] is None and a["outcome"] == "ok":
                t["tokens_reported"] = False   # unavailable, not zero
            t["prompt_tokens"] += a["prompt_tokens"] or 0
            t["output_tokens"] += a["output_tokens"] or 0
            if a.get("estimated_neurons") is not None:
                t["estimated_neurons"] = round(t.get("estimated_neurons", 0.0) + a["estimated_neurons"], 2)
        return {"requests": self.requests, "by_task": by_task,
                "duration_ms": int((time.monotonic() - self.started) * 1000)}


@dataclass
class TaskResult:
    ok: bool
    value: object = None
    provider: str | None = None
    model: str | None = None
    reason: str = ""
    attempts: int = 0


_FENCE = re.compile(r"```(?:json)?", re.I)
_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)


def extract_json(text: str):
    """Lenient: drop reasoning blocks and code fences, then parse the first {...} or [...] block."""
    text = _FENCE.sub("", _THINK.sub("", text or "")).strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    for opener, closer in (("{", "}"), ("[", "]")):
        start, end = text.find(opener), text.rfind(closer)
        if 0 <= start < end:
            try:
                return json.loads(text[start:end + 1])
            except ValueError:
                continue
    raise ValueError("no JSON found")


class Orchestrator:
    def __init__(self, settings: Settings | None = None, providers: dict[str, Provider] | None = None):
        self.settings = settings or load_settings()
        self.providers = providers if providers is not None else build_providers(self.settings.providers)
        self._cooldown: dict[str, float] = {}
        self._model_cooldown: dict[tuple, float] = {}
        self._lock = threading.Lock()
        self.stats: dict[str, dict] = {}

    # -- availability ------------------------------------------------------
    def cooling_down(self, name: str) -> bool:
        with self._lock:
            return self._cooldown.get(name, 0) > time.monotonic()

    def _cool(self, name: str, seconds: float):
        with self._lock:
            self._cooldown[name] = time.monotonic() + max(seconds, 1)

    def _model_resting(self, name: str, model: str) -> bool:
        with self._lock:
            return self._model_cooldown.get((name, model), 0) > time.monotonic()

    def _rest_model(self, name: str, model: str):
        """Deprecated / unknown / paid-only model: skip it (not the whole provider) for a day."""
        with self._lock:
            self._model_cooldown[(name, model)] = time.monotonic() + self.settings.model_cooldown_s

    def candidates(self, task: str, *, vision: bool = False, avoid: set | frozenset = frozenset(),
                   only: str | None = None):
        out = []
        for name in self.settings.routes.get(task, []):
            if only is not None and name != only:
                continue
            provider = self.providers.get(name)
            if provider is None or not provider.supports(vision) or self.cooling_down(name):
                continue
            for model in provider.models_for(vision):
                if ((name, model) not in avoid and not self._model_resting(name, model)
                        and not breaker.is_open(name, model)):
                    out.append((provider, model))
        return out

    def can_run(self, task: str, *, vision: bool = False, avoid=frozenset(), only: str | None = None) -> bool:
        return bool(self.candidates(task, vision=vision, avoid=avoid, only=only))

    # -- execution ---------------------------------------------------------
    def run_json(self, task: str, *, system: str, user: str, validate: Callable,
                 budget: ScanBudget, images: list[bytes] | None = None,
                 avoid=frozenset(), only: str | None = None) -> TaskResult:
        vision = bool(images)
        max_tokens = self.settings.max_tokens.get(task, 800)
        attempts = 0
        skipped_providers: set[str] = set()
        last = "no_provider_available"
        for provider, model in self.candidates(task, vision=vision, avoid=avoid, only=only):
            if provider.name in skipped_providers:
                continue
            if attempts >= self.settings.max_attempts_per_task or not budget.allows():
                last = "budget_exhausted"
                break
            try:
                provider.preflight()        # known-exhausted provider: do not spend a request on it
            except ProviderError as exc:
                last = exc.kind
                self._cool(provider.name, max(exc.retry_after or 0, self.settings.cooldown_s))
                skipped_providers.add(provider.name)
                continue
            if not breaker.allow(provider.name, model):      # circuit open (quota / rate limit): spend nothing
                last = "circuit_open"
                continue
            if not budget.reserve():
                last = "budget_exhausted"
                break
            attempts += 1
            entry = {"task": task, "provider": provider.name, "model": model, "outcome": "ok",
                     "prompt_tokens": None, "output_tokens": None, "duration_ms": 0}
            try:
                result = provider.complete(model=model, system=system, user=user,
                                           max_tokens=max_tokens, images=images)
                entry.update(prompt_tokens=result.prompt_tokens, output_tokens=result.output_tokens,
                             duration_ms=result.duration_ms, estimated_neurons=result.estimated_neurons)
                breaker.success(provider.name, model)
                value = validate(extract_json(result.text))   # untrusted until validated
                self._record(budget, entry)
                return TaskResult(True, value, provider.name, model, attempts=attempts)
            except ProviderError as exc:
                entry["outcome"] = exc.kind
                last = exc.kind
                breaker.failure(provider.name, model, classify(exc, provider.name))
                if exc.kind == "model_unavailable":
                    self._rest_model(provider.name, model)
                if exc.kind in PROVIDER_LEVEL_FAILURES:
                    long = exc.kind in ("payment", "auth", "quota_daily")   # will not fix itself in a minute
                    self._cool(provider.name, max(exc.retry_after or 0, self.settings.long_cooldown_s if long
                                                  else self.settings.cooldown_s))
                    skipped_providers.add(provider.name)
            except (ValueError, TypeError, KeyError) as exc:   # invalid structured output
                entry["outcome"] = "invalid"
                last = "invalid"
                logger.info("ai_task invalid output task=%s provider=%s err=%s",
                            task, provider.name, type(exc).__name__)
            self._record(budget, entry)
        return TaskResult(False, reason=last, attempts=attempts)

    def _record(self, budget: ScanBudget, entry: dict):
        with budget._lock:
            budget.attempts.append(entry)
        with self._lock:
            s = self.stats.setdefault(entry["provider"], {
                "requests": 0, "ok": 0, "failures": {}, "prompt_tokens": 0, "output_tokens": 0,
                "by_task": {}})
            s["requests"] += 1
            s["by_task"][entry["task"]] = s["by_task"].get(entry["task"], 0) + 1
            if entry["outcome"] == "ok":
                s["ok"] += 1
            else:
                s["failures"][entry["outcome"]] = s["failures"].get(entry["outcome"], 0) + 1
            s["prompt_tokens"] += entry["prompt_tokens"] or 0
            s["output_tokens"] += entry["output_tokens"] or 0
        logger.info("ai_task %s", json.dumps({"scan": budget.scan_id, **entry}))  # no keys, no images

    # -- monitoring --------------------------------------------------------
    def status(self) -> dict:
        now = time.monotonic()
        with self._lock:
            return {
                "agents_enabled": self.settings.agents_enabled,
                "routes": self.settings.routes,
                "circuits": breaker.snapshot(),      # open circuits (quota / rate limit) + per-model request accounting
                "budgets": {"max_requests_per_scan": self.settings.max_requests_per_scan,
                            "max_attempts_per_task": self.settings.max_attempts_per_task,
                            "scan_time_budget_s": self.settings.scan_time_budget_s},
                "providers": {
                    name: {
                        "configured": p.available(),
                        "enabled": self.settings.providers[name].enabled,
                        "text_models": list(p.config.models),
                        "vision_models": list(p.config.vision_models),
                        "cooldown_s": max(0, int(self._cooldown.get(name, 0) - now)),
                        "usage": self.stats.get(name, {}),
                        "quota": p.quota_status(),
                        "models_resting": sorted(m for (n, m), t in self._model_cooldown.items()
                                                 if n == name and t > now),
                    } for name, p in self.providers.items()
                },
            }


_instance: Orchestrator | None = None


def get_orchestrator() -> Orchestrator:
    global _instance
    if _instance is None:
        _instance = Orchestrator()
    return _instance
