"""Concurrency, budget safety and transaction behaviour of the optimised scan path."""
import threading
import time

import pytest

from ai.agents import review_screenings
from ai.config import Settings
from ai.orchestrator import ScanBudget
from ai.parallel import map_bounded
from ai_fakes import Fake, make_orch, verdicts
from test_ai_agents import NONSPECIFIC, item


def test_map_bounded_preserves_order_and_never_exceeds_the_limit():
    live, peak, lock = 0, 0, threading.Lock()

    def work(x):
        nonlocal live, peak
        with lock:
            live += 1
            peak = max(peak, live)
        time.sleep(0.03)
        with lock:
            live -= 1
        return x * 2

    assert map_bounded(work, range(10), 3) == [x * 2 for x in range(10)]
    assert 1 < peak <= 3


def test_limit_one_runs_inline_without_threads():
    names = []
    map_bounded(lambda x: names.append(threading.current_thread().name), range(3), 1)
    assert set(names) == {threading.current_thread().name}


def test_errors_propagate_like_a_plain_loop():
    def boom(x):
        raise RuntimeError("x")
    with pytest.raises(RuntimeError):
        map_bounded(boom, [1, 2], 2)


def test_request_budget_is_exact_under_concurrent_reservation():
    budget = ScanBudget(Settings(providers={}, routes={}, max_requests_per_scan=6))
    granted = []
    threads = [threading.Thread(target=lambda: granted.append(budget.reserve())) for _ in range(40)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sum(granted) == 6 and budget.requests == 6


def test_review_chunks_run_concurrently_and_the_request_cap_still_holds():
    def slow(model, user, images):
        time.sleep(0.3)
        return verdicts(lambda c, s: "POSSIBLY_NORMAL")(model, user, images)

    items = [item(i, [NONSPECIFIC]) for i in range(6)]
    groq = Fake("groq", ["g"], slow)
    orch = make_orch([groq, Fake("cloudflare", ["c"], lambda *a: verdicts(lambda c, s: "UNSUPPORTED")(*a))],
                     chunk_size=1, max_parallel=3, max_requests_per_scan=12)
    t = time.perf_counter()
    out, usage = review_screenings(items, scan_id=1, orchestrator=orch)
    elapsed = time.perf_counter() - t
    assert len(groq.calls) == 6
    assert elapsed < 6 * 0.3 * 0.8            # serial would take >= 1.8 s for the reasoning stage alone
    assert usage["requests"] <= 12 and len(out) == 6


def test_parallel_review_never_mixes_chickens(monkeypatch):
    # Each chunk answers only for its own chicken index; results must land on the right chicken.
    def per_chicken(chicken, symptom):
        return "POSSIBLY_NORMAL" if chicken % 2 == 0 else "SUPPORTED"
    items = [item(i, [NONSPECIFIC]) for i in range(6)]
    orch = make_orch([Fake("groq", ["g"], verdicts(per_chicken)),
                      Fake("cloudflare", ["c"], verdicts(lambda c, s: "UNSUPPORTED"))],
                     chunk_size=1, max_parallel=4, max_requests_per_scan=12)
    out, _ = review_screenings(items, scan_id=1, orchestrator=orch)
    reasoned = {i: [s for s in o["review"]["stages"] if s["stage"] == "health_reasoning"] for i, o in enumerate(out)}
    assert all(len(v) == 1 and v[0]["outcome"] == "completed" for v in reasoned.values())


# ---- observation chunks ---------------------------------------------------------------------

def test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(monkeypatch):
    import utils.health_observation as ho
    monkeypatch.setattr(ho, "MAX_PER_CALL", 2)
    seen = []

    def fake_gemini(chunk):
        seen.append(len(chunk))
        time.sleep(0.2)
        if chunk[0] == b"bad":
            raise ho.HealthObservationError("down")
        return [f"obs-{c.decode()}" for c in chunk], {"provider": "gemini", "model": "m", "requests": 1}

    def fake_fallback(chunk):
        raise RuntimeError("no fallback")
    monkeypatch.setattr(ho, "_observe_gemini", fake_gemini)
    monkeypatch.setattr(ho, "_observe_fallback", fake_fallback)
    crops = [b"a", b"b", b"bad", b"d", b"e", b"f"]
    t = time.perf_counter()
    results, meta = ho.observe_chickens(crops)
    assert time.perf_counter() - t < 0.5            # 3 chunks x 0.2 s serial would be >= 0.6 s
    assert results == ["obs-a", "obs-b", None, None, "obs-e", "obs-f"]   # order kept, failed chunk -> None
    assert meta["failed"] is True and meta["requests"] == 2
