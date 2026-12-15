"""Quota-aware provider resilience shared by every direct vision/text call (free tiers only, no new keys).

Problem measured 2026-12-15: after the free daily quota was gone, one scan still fired 100+ doomed requests
(`chicken check failed on gemini-2.5-flash: quota` x131) because each call site looped over its models with no memory.

This module adds that memory:
  * classify(): a failure becomes rate_limit (temporary, retry soon) | quota_daily (exhausted until reset) | auth | payment |
    model_unavailable | transient | other. Only the exception's HTTP status and a lowercase peek at its text are used for
    the decision; the text/body is never logged or stored, and no credential is ever read.
  * CircuitBreaker: closed -> open -> half-open. An OPEN circuit refuses calls instantly. When the open period ends exactly
    ONE probe request is allowed; success closes the circuit, failure re-opens it (rate limits back off exponentially).
    A daily-quota circuit is probed about once an hour, never retried per scan.
  * Request accounting per provider/model (requests, ok, failures by kind, calls refused by the circuit).
  * SingleFlight: identical concurrent requests are asked once.

Nothing here decides a verdict or invents data: when every circuit is open the callers get "no answer" and keep their
existing fail-safe behaviour (unverified / unavailable, never a guess).
"""
from __future__ import annotations

import logging
import os
import re
import threading
import time
from dataclasses import dataclass
from typing import Callable

from ai.providers_errors import failure_kind

logger = logging.getLogger("poultry.resilience")

RATE_LIMIT = "rate_limit"
QUOTA_DAILY = "quota_daily"
AUTH = "auth"
PAYMENT = "payment"
MODEL_UNAVAILABLE = "model_unavailable"
TRANSIENT = "transient"
OTHER = "other"

_DAILY = ("perday", "per_day", "per day", "per-day", "daily", "free-models-per-day", "requests_per_day")
_RETRY = re.compile(r"retry(?:delay|[- ]after|[^0-9]{0,12})[^0-9]{0,12}(\d+(?:\.\d+)?)\s*(?:s|sec)", re.I)


class CircuitOpen(Exception):
    """The provider/model circuit is open: the call was refused WITHOUT sending a request."""

    def __init__(self, provider: str, model: str | None, kind: str):
        super().__init__(f"circuit open for {provider}/{model or '*'} ({kind})")
        self.provider, self.model, self.kind = provider, model, kind


@dataclass(frozen=True)
class Failure:
    kind: str
    scope: str                  # "model" or "provider"
    retry_after: float | None = None
    status: int | None = None


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, "") or default)
    except ValueError:
        return default


def classify(exc: BaseException, provider: str) -> Failure:
    """Map any SDK/HTTP exception onto a Failure. Reads status + a lowercase peek at the text for the DECISION only."""
    if hasattr(exc, "kind") and hasattr(exc, "retry_after"):               # our own ProviderError
        kind, retry = exc.kind, exc.retry_after
        mapped = {"quota": RATE_LIMIT, "quota_daily": QUOTA_DAILY, "capacity": RATE_LIMIT, "auth": AUTH, "payment": PAYMENT,
                  "model_unavailable": MODEL_UNAVAILABLE, "timeout": TRANSIENT, "unavailable": TRANSIENT}.get(kind, OTHER)
        scope = "provider" if mapped in (AUTH, PAYMENT) else "model"
        return Failure(mapped, scope, retry)
    http_kind, status = failure_kind(exc)
    text = ""
    try:
        text = str(exc).lower()[:800]
    except Exception:  # noqa: BLE001
        pass
    retry = None
    match = _RETRY.search(text)
    if match:
        retry = float(match.group(1))
    headers = getattr(getattr(exc, "response", None), "headers", None)
    if retry is None and headers is not None:
        try:
            retry = float(headers.get("retry-after"))
        except (TypeError, ValueError, AttributeError):
            pass
    if http_kind == "quota":
        if any(token in text for token in _DAILY):
            # OpenRouter's free-model cap is per ACCOUNT; Gemini's free quota is per MODEL.
            scope = "provider" if provider.startswith("openrouter") else "model"
            return Failure(QUOTA_DAILY, scope, retry, status)
        return Failure(RATE_LIMIT, "model", retry, status)
    if http_kind == "auth":
        return Failure(AUTH, "provider", None, status)
    if http_kind == "payment":
        return Failure(PAYMENT, "provider", None, status)
    if http_kind == "model_unavailable":
        return Failure(MODEL_UNAVAILABLE, "model", None, status)
    if http_kind in ("timeout", "unavailable"):
        return Failure(TRANSIENT, "model", retry, status)
    return Failure(OTHER, "model", None, status)


class CircuitBreaker:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._state: dict[tuple[str, str], dict] = {}
        self.usage: dict[str, dict] = {}

    # -- tuning (env, free-tier defaults) -----------------------------------------------------------
    @staticmethod
    def _open_seconds(kind: str, retry_after: float | None, consecutive: int) -> float:
        if kind == QUOTA_DAILY:
            return max(_env_float("AI_QUOTA_DAILY_PROBE_S", 3600.0), retry_after or 0.0)
        if kind in (AUTH, PAYMENT):
            return _env_float("AI_AUTH_COOLDOWN_S", 21600.0)
        if kind == MODEL_UNAVAILABLE:
            return _env_float("AI_MODEL_COOLDOWN_S", 86400.0)
        base = _env_float("AI_RATE_LIMIT_BACKOFF_S", 30.0) if kind == RATE_LIMIT else _env_float("AI_TRANSIENT_BACKOFF_S", 15.0)
        cap = 300.0 if kind == RATE_LIMIT else 120.0
        wait = retry_after if retry_after else base * (2 ** max(0, consecutive - 1))
        return min(max(wait, 5.0), cap)

    def _keys(self, provider: str, model: str | None):
        return [(provider, "*")] + ([(provider, model)] if model else [])

    def _count(self, provider: str, model: str | None) -> dict:
        return self.usage.setdefault(f"{provider}/{model or '*'}", {"requests": 0, "ok": 0, "failures": {}, "refused_open": 0})

    # -- decision -----------------------------------------------------------------------------------
    def allow(self, provider: str, model: str | None = None) -> bool:
        """True = a request may be sent (closed, or this caller is the single half-open probe)."""
        now = self._clock()
        with self._lock:
            probes = []
            for key in self._keys(provider, model):
                st = self._state.get(key)
                if not st:
                    continue
                if now < st["open_until"] or st["probing"]:
                    self._count(provider, model)["refused_open"] += 1
                    return False
                probes.append(key)
            for key in probes:
                self._state[key]["probing"] = True
            return True

    def is_open(self, provider: str, model: str | None = None) -> bool:
        """Non-consuming check (does not take the half-open probe)."""
        now = self._clock()
        with self._lock:
            return any(key in self._state and (now < self._state[key]["open_until"] or self._state[key]["probing"])
                       for key in self._keys(provider, model))

    def reason(self, provider: str, model: str | None = None) -> str | None:
        with self._lock:
            for key in self._keys(provider, model):
                if key in self._state:
                    return self._state[key]["kind"]
        return None

    def success(self, provider: str, model: str | None = None) -> None:
        with self._lock:
            for key in self._keys(provider, model):
                self._state.pop(key, None)
            c = self._count(provider, model)
            c["requests"] += 1
            c["ok"] += 1

    def failure(self, provider: str, model: str | None, failure: Failure) -> None:
        now = self._clock()
        with self._lock:
            c = self._count(provider, model)
            c["requests"] += 1
            c["failures"][failure.kind] = c["failures"].get(failure.kind, 0) + 1
            if failure.kind == OTHER:
                for key in self._keys(provider, model):          # a probe that failed for a non-provider reason must not wedge
                    if key in self._state:
                        self._state[key]["probing"] = False
                return
            key = (provider, "*") if failure.scope == "provider" else (provider, model or "*")
            previous = self._state.get(key, {})
            consecutive = previous.get("consecutive", 0) + 1 if previous.get("kind") == failure.kind else 1
            seconds = self._open_seconds(failure.kind, failure.retry_after, consecutive)
            self._state[key] = {"kind": failure.kind, "open_until": now + seconds, "probing": False, "consecutive": consecutive}
            for other in self._keys(provider, model):
                if other != key and other in self._state:
                    self._state[other]["probing"] = False
        logger.warning("circuit open provider=%s model=%s kind=%s for %.0fs", provider, model or "*", failure.kind, seconds)

    def reset(self) -> None:
        with self._lock:
            self._state.clear()
            self.usage.clear()

    def snapshot(self) -> dict:
        now = self._clock()
        with self._lock:
            return {"open": [{"provider": p, "model": m, "kind": s["kind"], "seconds_left": max(0, int(s["open_until"] - now)),
                              "consecutive": s["consecutive"]} for (p, m), s in sorted(self._state.items())],
                    "usage": {k: {**v, "failures": dict(v["failures"])} for k, v in self.usage.items()}}


breaker = CircuitBreaker()


def guarded(provider: str, model: str | None, call: Callable[[], object], cb: CircuitBreaker | None = None):
    """Run one provider request through the circuit. Raises CircuitOpen WITHOUT sending when the circuit is open;
    otherwise re-raises the original exception after recording it."""
    cb = cb or breaker
    if not cb.allow(provider, model):
        raise CircuitOpen(provider, model, cb.reason(provider, model) or "open")
    try:
        result = call()
    except CircuitOpen:
        raise
    except Exception as exc:  # noqa: BLE001
        cb.failure(provider, model, classify(exc, provider))
        raise
    cb.success(provider, model)
    return result


class SingleFlight:
    """Identical concurrent requests are asked once; the others wait and share the answer (including 'no answer')."""

    def __init__(self):
        self._lock = threading.Lock()
        self._inflight: dict[str, threading.Event] = {}
        self._results: dict[str, object] = {}

    def run(self, key: str, fn: Callable[[], object]):
        with self._lock:
            event = self._inflight.get(key)
            leader = event is None
            if leader:
                event = self._inflight[key] = threading.Event()
        if not leader:
            event.wait(timeout=120)
            return self._results.get(key)
        try:
            value = fn()
            with self._lock:
                self._results[key] = value
            return value
        finally:
            event.set()
            with self._lock:
                self._inflight.pop(key, None)
            timer = threading.Timer(5.0, lambda: self._results.pop(key, None))
            timer.daemon = True
            timer.start()
