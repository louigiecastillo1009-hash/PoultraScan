"""Quota-aware provider resilience: classification, circuit states, probing, accounting, single-flight."""
import threading
import time

import pytest

from ai.providers_errors import ProviderError
from ai.resilience import (AUTH, MODEL_UNAVAILABLE, QUOTA_DAILY, RATE_LIMIT, TRANSIENT, CircuitBreaker, CircuitOpen, SingleFlight,
                           classify, guarded)


class Http(Exception):
    def __init__(self, status, text="", headers=None):
        super().__init__(text)
        self.status_code = status
        self.response = type("R", (), {"status_code": status, "headers": headers or {}})()


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


# ------------------------------------------------------------------------------ classification
def test_a_429_with_a_per_minute_message_is_a_temporary_rate_limit_with_its_retry_delay():
    f = classify(Http(429, "Quota exceeded for metric GenerateRequestsPerMinutePerProjectPerModel. Please retry in 23.5s."), "gemini")
    assert (f.kind, f.scope, f.retry_after) == (RATE_LIMIT, "model", 23.5)


def test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion():
    f = classify(Http(429, "GenerateRequestsPerDayPerProjectPerModel-FreeTier exceeded"), "gemini")
    assert (f.kind, f.scope) == (QUOTA_DAILY, "model")                      # Gemini's free quota is per model
    g = classify(Http(429, "Rate limit exceeded: free-models-per-day. Add 10 credits"), "openrouter")
    assert (g.kind, g.scope) == (QUOTA_DAILY, "provider")                   # OpenRouter's cap is per account


def test_other_statuses_map_to_their_kinds_and_our_own_provider_errors_pass_through():
    assert classify(Http(401), "gemini").kind == AUTH and classify(Http(401), "gemini").scope == "provider"
    assert classify(Http(404), "gemini").kind == MODEL_UNAVAILABLE
    assert classify(Http(503), "gemini").kind == TRANSIENT
    assert classify(ProviderError("quota_daily", "x", 120), "cloudflare").kind == QUOTA_DAILY
    assert classify(ValueError("bad json"), "gemini").kind == "other"


def test_the_error_text_is_never_part_of_the_failure_record():
    f = classify(Http(429, "secret-token-abc perday"), "gemini")
    assert "secret" not in repr(f)


# ------------------------------------------------------------------------------ circuit
def test_an_exhausted_provider_is_not_retried_per_request_but_probed_once_when_the_window_ends():
    clock = Clock()
    cb = CircuitBreaker(clock)
    assert cb.allow("gemini", "m")
    cb.failure("gemini", "m", classify(Http(429, "per day quota"), "gemini"))
    for _ in range(50):                                                       # a whole benchmark worth of requests
        assert not cb.allow("gemini", "m")
    assert cb.usage["gemini/m"]["refused_open"] == 50 and cb.usage["gemini/m"]["requests"] == 1
    clock.t += 3601
    assert cb.allow("gemini", "m")                                            # exactly ONE probe
    assert not cb.allow("gemini", "m")                                        # concurrent callers still refused
    cb.failure("gemini", "m", classify(Http(429, "per day quota"), "gemini"))
    assert not cb.allow("gemini", "m")                                        # failed probe: closed again for another window
    clock.t += 3601
    assert cb.allow("gemini", "m")
    cb.success("gemini", "m")
    assert cb.allow("gemini", "m") and cb.allow("gemini", "m")                # recovered: normal flow


def test_a_rate_limit_backs_off_exponentially_but_stays_short():
    clock = Clock()
    cb = CircuitBreaker(clock)
    waits = []
    for _ in range(5):
        cb.failure("gemini", "m", classify(Http(429, "too many requests per minute"), "gemini"))
        waits.append(cb.snapshot()["open"][0]["seconds_left"])
        clock.t += waits[-1] + 1
        assert cb.allow("gemini", "m")                                        # the probe after each window
    assert waits == sorted(waits) and waits[0] == 30 and max(waits) <= 300


def test_rate_limit_and_daily_quota_are_kept_apart():
    cb = CircuitBreaker(Clock())
    cb.failure("gemini", "m", classify(Http(429, "retry in 10s"), "gemini"))
    assert cb.snapshot()["open"][0]["kind"] == RATE_LIMIT and cb.snapshot()["open"][0]["seconds_left"] <= 30
    cb.failure("gemini", "n", classify(Http(429, "daily limit"), "gemini"))
    kinds = {o["model"]: o["kind"] for o in cb.snapshot()["open"]}
    assert kinds == {"m": RATE_LIMIT, "n": QUOTA_DAILY}


def test_a_model_level_circuit_does_not_block_the_other_models_but_a_provider_level_one_blocks_all():
    cb = CircuitBreaker(Clock())
    cb.failure("gemini", "flash", classify(Http(429, "per day"), "gemini"))
    assert not cb.allow("gemini", "flash") and cb.allow("gemini", "flash-lite")
    cb.failure("openrouter", "a", classify(Http(429, "free-models-per-day"), "openrouter"))
    assert not cb.allow("openrouter", "a") and not cb.allow("openrouter", "b")


def test_a_non_provider_failure_never_opens_a_circuit():
    cb = CircuitBreaker(Clock())
    cb.failure("gemini", "m", classify(ValueError("invalid json"), "gemini"))
    assert cb.allow("gemini", "m") and cb.snapshot()["open"] == []


def test_guarded_sends_nothing_when_open_and_records_success_and_failure():
    cb = CircuitBreaker(Clock())
    sent = []

    def ok():
        sent.append(1)
        return "answer"

    def quota():
        sent.append(1)
        raise Http(429, "per day")

    assert guarded("gemini", "m", ok, cb) == "answer"
    with pytest.raises(Http):
        guarded("gemini", "m", quota, cb)
    with pytest.raises(CircuitOpen):
        guarded("gemini", "m", ok, cb)
    assert len(sent) == 2                                                     # the third call sent NOTHING
    use = cb.snapshot()["usage"]["gemini/m"]
    assert use["requests"] == 2 and use["ok"] == 1 and use["failures"] == {QUOTA_DAILY: 1} and use["refused_open"] == 1


# ------------------------------------------------------------------------------ single flight
def test_identical_concurrent_questions_are_asked_once():
    flight, calls, results = SingleFlight(), [], []
    gate = threading.Event()

    def slow():
        calls.append(1)
        gate.wait(2)
        return "answer"

    threads = [threading.Thread(target=lambda: results.append(flight.run("k", slow))) for _ in range(4)]
    for t in threads:
        t.start()
    time.sleep(0.2)
    gate.set()
    for t in threads:
        t.join()
    assert results == ["answer"] * 4 and len(calls) == 1


# ------------------------------------------------------------------------------ the real call sites
def test_the_object_validation_chain_stops_hitting_an_exhausted_gemini_model(monkeypatch):
    """Regression for the measured 131 doomed requests: after the first daily-quota answer the chain sends nothing more."""
    from utils import chicken_verifier, gemini_image_counter as gc
    sent = []

    class Models:
        def generate_content(self, model, contents):
            sent.append(model)
            raise Http(429, "GenerateRequestsPerDayPerProjectPerModel-FreeTier")

    monkeypatch.setattr(gc, "client", type("C", (), {"models": Models()})())
    monkeypatch.setattr(gc, "_build_model_chain", lambda: [("m1", "free"), ("m2", "free")])
    monkeypatch.setattr("utils.openrouter_vision.OPENROUTER_API_KEY", "", raising=False)
    for _ in range(20):
        assert chicken_verifier._ask_models(b"\xff\xd8\xff", "q", lambda t: {"ok": 1}) is None
    assert sorted(sent) == ["m1", "m2"]                                       # one request per model, ever
