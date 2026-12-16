"""/api/scan/validate in isolation: bounded, structured failures, no AI provider, no DB."""
import io
import threading

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

import routes.scan_validation_route as route
from middleware.auth_middleware import get_current_user_id
from scan_cv.detector import DetectorUnavailable


def jpeg(w=640, h=480):
    out = io.BytesIO()
    Image.new("RGB", (w, h), "gray").save(out, "JPEG")
    return out.getvalue()


ACCEPTED = {"mode": "single", "accepted": True, "guidance": {"message": "Ready"}, "detections": [],
            "total_detected": 1}


@pytest.fixture
def client(monkeypatch):
    app = FastAPI()
    app.include_router(route.router)
    app.dependency_overrides[get_current_user_id] = lambda: 1
    # Any AI provider call during validation is a bug.
    monkeypatch.setattr(httpx, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("provider called")))
    monkeypatch.setattr("services.scan_validation_service.analyze", lambda *_, **__: dict(ACCEPTED))
    return TestClient(app, raise_server_exceptions=False)


def post(client, data, mode="single", name="f.jpg"):
    return client.post("/api/scan/validate", files={"image": (name, data, "image/jpeg")}, data={"mode": mode})


@pytest.mark.parametrize("mode", ["single", "multiple"])
def test_valid_frame_is_accepted_for_both_modes_without_any_provider_call(client, mode):
    r = post(client, jpeg(), mode)
    assert r.status_code == 200 and r.json()["accepted"] is True


def test_invalid_inputs_get_structured_400s_not_500s(client):
    assert post(client, b"").status_code == 400
    assert post(client, b"not an image").status_code == 400
    assert post(client, b"\xff\xd8\xff garbage").status_code == 400
    assert post(client, jpeg(), mode="nonsense").status_code == 400
    r = post(client, b"x" * (10 * 1024 * 1024 + 5))
    assert r.status_code == 400 and "detail" in r.json()


def test_absurd_dimensions_are_refused_before_decoding(client, monkeypatch):
    monkeypatch.setattr("utils.image_converter.MAX_PIXELS", 1000)   # the single shared budget
    r = post(client, jpeg(100, 100))
    assert r.status_code == 400 and "too large" in r.json()["detail"]


def test_detector_failure_is_503_never_a_silent_pass(client, monkeypatch):
    monkeypatch.setattr("services.scan_validation_service.analyze",
                        lambda *_, **__: (_ for _ in ()).throw(DetectorUnavailable("x")))
    r = post(client, jpeg())
    assert r.status_code == 503 and "temporarily unavailable" in r.json()["detail"]


@pytest.mark.parametrize("exc", [RuntimeError("boom internal path /srv/x"), MemoryError()])
def test_unexpected_errors_become_a_generic_503_without_internals(client, monkeypatch, exc):
    monkeypatch.setattr("services.scan_validation_service.analyze", lambda *_, **__: (_ for _ in ()).throw(exc))
    r = post(client, jpeg())
    assert r.status_code == 503 and "/srv" not in r.text and "boom" not in r.text


def test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(client, monkeypatch):
    monkeypatch.setattr(route, "_gate", threading.BoundedSemaphore(1))
    started, release = threading.Event(), threading.Event()

    def slow(*_, **__):
        started.set()
        release.wait(5)
        return dict(ACCEPTED)
    monkeypatch.setattr("services.scan_validation_service.analyze", slow)
    first = []
    t = threading.Thread(target=lambda: first.append(post(client, jpeg())))
    t.start()
    assert started.wait(5)
    busy = post(client, jpeg())
    release.set()
    t.join()
    assert busy.status_code == 429 and busy.headers["retry-after"] == "2"
    assert first[0].status_code == 200
    assert post(client, jpeg()).status_code == 200       # capacity is released afterwards


def test_gate_is_released_after_a_failure(client, monkeypatch):
    monkeypatch.setattr(route, "_gate", threading.BoundedSemaphore(1))
    monkeypatch.setattr("services.scan_validation_service.analyze", lambda *_, **__: (_ for _ in ()).throw(RuntimeError()))
    for _ in range(3):
        assert post(client, jpeg()).status_code == 503     # never 429: the slot is always returned


def test_runtime_endpoint_reports_memory_without_secrets(client):
    r = client.get("/api/scan/runtime")
    assert r.status_code == 200
    assert set(r.json()) >= {"rss_mb", "memory_limit_mb", "detector_loaded", "cpu_count"}
