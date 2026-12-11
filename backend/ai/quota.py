"""Cloudflare Workers AI daily allocation tracking.

Cloudflare's free allocation is 10,000 neurons/day, reset at 00:00 UTC. Neurons are not tokens and
the account may be used by other apps, so this ledger is only an ESTIMATE used to stop early with a
safety margin. Cloudflare's own response (error 3036) is authoritative: it marks the allocation as
confirmed exhausted until the next reset. The estimate is persisted best-effort to a small JSON
file (an ephemeral disk may lose it on restart, which only makes the estimate optimistic).
"""
from __future__ import annotations

import json
import os
import threading
from datetime import datetime, time as dtime, timedelta, timezone
from typing import Callable

from ai.providers_errors import ProviderError

USD_PER_1000_NEURONS = 0.011   # Cloudflare pricing page

# model -> (neurons per M input tokens, neurons per M output tokens, basis)
# "published": figures stated on the model page. "derived": USD price per M tokens from the pricing
# page divided by USD_PER_1000_NEURONS (an approximation). Unknown models are NOT estimated.
NEURON_RATES: dict[str, tuple[float, float, str]] = {
    "@cf/qwen/qwen3-30b-a3b-fp8": (4625.0, 30475.0, "published"),
    "@cf/meta/llama-3.2-11b-vision-instruct": (0.049 / USD_PER_1000_NEURONS * 1000,
                                               0.676 / USD_PER_1000_NEURONS * 1000, "derived"),
    "@cf/mistralai/mistral-small-3.1-24b-instruct": (0.351 / USD_PER_1000_NEURONS * 1000,
                                                     0.555 / USD_PER_1000_NEURONS * 1000, "derived"),
    "@cf/moondream/moondream3.1-9B-A2B": (0.300 / USD_PER_1000_NEURONS * 1000,
                                          1.000 / USD_PER_1000_NEURONS * 1000, "derived"),
}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class NeuronLedger:
    def __init__(self, path: str, budget: int, margin: int, now: Callable[[], datetime] = _utcnow):
        self.path, self.budget, self.margin, self._now = path, budget, margin, now
        self._lock = threading.Lock()
        self._state = self._load()

    # -- time ---------------------------------------------------------------
    def seconds_to_reset(self) -> int:
        now = self._now()
        nxt = datetime.combine(now.date() + timedelta(days=1), dtime(0, 0), tzinfo=timezone.utc)
        return max(1, int((nxt - now).total_seconds()))

    # -- state --------------------------------------------------------------
    def _fresh(self) -> dict:
        return {"date": self._now().date().isoformat(), "estimated_neurons": 0.0, "requests": 0,
                "unestimated_requests": 0, "confirmed_exhausted": False}

    def _load(self) -> dict:
        try:
            with open(self.path, encoding="utf-8") as fh:
                state = json.load(fh)
            if isinstance(state, dict) and state.get("date") == self._now().date().isoformat():
                return {**self._fresh(), **state}
        except (OSError, ValueError):
            pass
        return self._fresh()

    def _roll(self):
        if self._state.get("date") != self._now().date().isoformat():
            self._state = self._fresh()     # new UTC day: allocation reset

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as fh:
                json.dump(self._state, fh)
        except OSError:
            pass                              # best effort only

    # -- API ----------------------------------------------------------------
    @staticmethod
    def estimate(model: str, prompt_tokens, output_tokens) -> tuple[float | None, str | None]:
        rate = NEURON_RATES.get(model)
        if rate is None or prompt_tokens is None or output_tokens is None:
            return None, None
        return (prompt_tokens * rate[0] + output_tokens * rate[1]) / 1_000_000, rate[2]

    def preflight(self):
        """Raise before spending a request when today's allocation is (believed) used up."""
        with self._lock:
            self._roll()
            if self._state["confirmed_exhausted"]:
                raise ProviderError("quota_daily", "Cloudflare reported the daily allocation used up",
                                    retry_after=self.seconds_to_reset())
            if self._state["estimated_neurons"] >= max(self.budget - self.margin, 0):
                raise ProviderError("quota_daily", "estimated daily neuron budget reached",
                                    retry_after=self.seconds_to_reset())

    def record(self, model: str, prompt_tokens, output_tokens) -> float | None:
        neurons, _ = self.estimate(model, prompt_tokens, output_tokens)
        with self._lock:
            self._roll()
            self._state["requests"] += 1
            if neurons is None:
                self._state["unestimated_requests"] += 1
            else:
                self._state["estimated_neurons"] += neurons
            self._save()
        return neurons

    def mark_exhausted(self):
        with self._lock:
            self._roll()
            self._state["confirmed_exhausted"] = True
            self._save()

    def snapshot(self) -> dict:
        with self._lock:
            self._roll()
            s = dict(self._state)
        return {
            "date_utc": s["date"], "requests_today": s["requests"],
            "estimated_neurons_today": round(s["estimated_neurons"], 1),
            "requests_without_estimate": s["unestimated_requests"],
            "daily_budget_neurons": self.budget, "safety_margin_neurons": self.margin,
            "confirmed_exhausted_by_cloudflare": s["confirmed_exhausted"],
            "seconds_to_reset": self.seconds_to_reset(),
            "note": "Estimates only: neurons are not tokens, rates exist only for some models, "
                    "and other apps on the same account also consume the allocation.",
        }
