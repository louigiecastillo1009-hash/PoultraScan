"""Coverage benchmark harness: stratified plan, disruption exclusion, resume, quota stop. No provider is contacted."""
import importlib.util
import json
import os

from ai.resilience import breaker, classify

_spec = importlib.util.spec_from_file_location(
    "bench", os.path.join(os.path.dirname(__file__), "..", "scripts", "benchmark_assessment_coverage.py"))
bench = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bench)


class Http(Exception):
    def __init__(self, status, text=""):
        super().__init__(text)
        self.status_code = status


def test_plan_is_stratified_deterministic_and_limited_per_size():
    labels = {f"p{i}.jpg": {"chickens": 1 + i % 6} for i in range(60)}
    a = bench.plan(labels, 2, [1, 2, 3, 4, 5, 6])
    assert a == bench.plan(labels, 2, [1, 2, 3, 4, 5, 6])
    assert sorted({n for _, n in a}) == [1, 2, 3, 4, 5, 6] and all(sum(1 for _, n in a if n == s) == 2 for s in range(1, 7))
    assert bench.plan(labels, 5, [3]) and {n for _, n in bench.plan(labels, 5, [3])} == {3}


def _rec(photo, n, weights, disrupted=False):
    return {"photo": photo, "verified": n, "provider_requests": 2, "provider_disruption": disrupted,
            "chickens": [{"weight": 1.9 if w else None, "fat_g": 100 if w else None, "oil_g": 50 if w else None,
                          "reasons": [] if w else ["TOO_FAR"]} for w in weights]}


def test_disrupted_photos_are_excluded_from_coverage_and_reported_separately():
    recs = [_rec("a", 2, [True, False]), _rec("b", 2, [False, False], disrupted=True)]
    s = bench.summarise(recs)
    assert s["coverage_by_group_size"][2]["weight_pct"] == 50.0 and s["coverage_by_group_size"][2]["chickens"] == 2
    assert s["operational"]["photos_provider_disrupted"] == 1 and s["operational"]["disrupted_photos"] == ["b"]


def test_a_torn_last_line_is_ignored_on_resume(tmp_path):
    f = tmp_path / "c.jsonl"
    f.write_text(json.dumps(_rec("a", 1, [True])) + "\n" + '{"photo": "b", "verif', encoding="utf-8")
    assert list(bench.load_done(str(f))) == ["a"]


def test_provider_exhaustion_detection_requires_every_provider_to_be_out(monkeypatch):
    monkeypatch.setattr("utils.health_observation.FREE_MODELS", ["m1", "m2"])
    assert not bench.providers_exhausted()
    for m in ("m1", "m2"):
        breaker.failure("gemini", m, classify(Http(429, "per day"), "gemini"))
    assert not bench.providers_exhausted()                      # OpenRouter still available -> keep going
    breaker.failure("openrouter", "x", classify(Http(429, "free-models-per-day"), "openrouter"))
    assert bench.providers_exhausted()


def test_rate_limit_alone_does_not_count_as_exhausted(monkeypatch):
    monkeypatch.setattr("utils.health_observation.FREE_MODELS", ["m1"])
    breaker.failure("gemini", "m1", classify(Http(429, "retry in 10s"), "gemini"))
    breaker.failure("openrouter", "x", classify(Http(429, "retry in 10s"), "openrouter"))
    assert not bench.providers_exhausted()                      # temporary: wait, do not abort the benchmark


def test_request_estimate_grows_with_group_size_and_repeat():
    assert bench.estimate_requests(6, False) < bench.estimate_requests(6, True)
    assert bench.estimate_requests(1, False) < bench.estimate_requests(6, False)
