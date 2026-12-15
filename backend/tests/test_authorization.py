"""Cross-user authorization: one farmer must never read, change or delete another farmer's records, and a retried
"start scan" request must never create a second scan record. Real routers, real SQL, in-memory SQLite; only the
identity of the caller is injected (X-Test-User)."""
import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import models.activity_log, models.ai_prediction, models.chicken_image, models.detected_chicken, models.farm  # noqa: F401,E401
import models.journal_entry, models.notification, models.research_sample, models.scan_photo, models.user  # noqa: F401,E401
from database.base import Base
from database.database import get_db
from middleware.auth_middleware import get_current_user_id
from models.activity_log import ActivityLog
from models.chicken_image import ChickenImage
from models.detected_chicken import DetectedChicken
from models.farm import Farm
from models.notification import Notification
from models.scan_session import ScanSession, ScanType
from models.scan_summary import ScanSummary
from routes import (activity_log_route, chicken_image_route, farm_route, notification_route, research_route,
                    scan_session_route, scan_summary_route)


@pytest.fixture()
def env():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Local = sessionmaker(bind=engine)
    with Local() as s:
        s.add_all([Farm(id=1, user_id=1, farm_name="Mine", location="x", capacity=10),
                   Farm(id=2, user_id=2, farm_name="Theirs", location="x", capacity=10),
                   ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD),
                   ScanSession(id=2, farm_id=2, scan_type=ScanType.UPLOAD),
                   DetectedChicken(id=10, scan_session_id=1), DetectedChicken(id=20, scan_session_id=2),
                   ChickenImage(id=100, detected_chicken_id=10, image_type="FRONT", image_url="static/a.jpg"),
                   ChickenImage(id=200, detected_chicken_id=20, image_type="FRONT", image_url="static/b.jpg"),
                   ScanSummary(id=1, scan_session_id=1, total_detected=1), ScanSummary(id=2, scan_session_id=2, total_detected=3),
                   Notification(id=1, user_id=1, title="a", message="b"), Notification(id=2, user_id=2, title="c", message="d"),
                   ActivityLog(id=1, user_id=1, action="x"), ActivityLog(id=2, user_id=2, action="y")])
        s.commit()
    app = FastAPI()
    for module in (scan_session_route, scan_summary_route, farm_route, chicken_image_route, notification_route, activity_log_route, research_route):
        app.include_router(module.router)

    def db():
        with Local() as session:
            yield session

    app.dependency_overrides[get_db] = db
    def caller(request: Request) -> int:
        return int(request.headers.get("X-Test-User", "1"))

    app.dependency_overrides[get_current_user_id] = caller
    return TestClient(app, raise_server_exceptions=False), Local


# ---------------------------------------------------------------- scan sessions
def test_a_farmer_cannot_read_another_farmers_scan_session(env):
    client, _ = env
    assert client.get("/api/scan-sessions/2", headers={"X-Test-User": "1"}).status_code == 404
    assert client.get("/api/scan-sessions/1", headers={"X-Test-User": "1"}).status_code == 200


def test_listing_sessions_only_returns_the_callers_own(env):
    client, _ = env
    ids = [s["id"] for s in client.get("/api/scan-sessions/", headers={"X-Test-User": "1"}).json()]
    assert ids == [1]


def test_a_farmer_cannot_list_another_farms_sessions(env):
    client, _ = env
    assert client.get("/api/scan-sessions/farm/2", headers={"X-Test-User": "1"}).status_code == 404


def test_a_farmer_cannot_change_or_delete_another_farmers_session(env):
    client, Local = env
    assert client.put("/api/scan-sessions/2/status", json={"status": "FAILED"}, headers={"X-Test-User": "1"}).status_code == 404
    assert client.delete("/api/scan-sessions/2", headers={"X-Test-User": "1"}).status_code == 404
    with Local() as s:
        assert s.get(ScanSession, 2) is not None and s.get(ScanSession, 2).status.value == "PROCESSING"


def test_a_farmer_cannot_start_a_scan_on_another_farm(env):
    client, Local = env
    r = client.post("/api/scan-sessions/", json={"farm_id": 2, "scan_type": "UPLOAD"}, headers={"X-Test-User": "1"})
    assert r.status_code == 404
    with Local() as s:
        assert s.query(ScanSession).filter(ScanSession.farm_id == 2).count() == 1


# ---------------------------------------------------------------- duplicate prevention
def test_a_retried_start_scan_request_returns_the_same_session(env):
    client, Local = env
    body = {"farm_id": 1, "scan_type": "WEBCAM", "client_request_id": "req-abc-123456"}
    first = client.post("/api/scan-sessions/", json=body, headers={"X-Test-User": "1"})
    again = client.post("/api/scan-sessions/", json=body, headers={"X-Test-User": "1"})
    assert first.status_code == 201 and again.status_code == 200
    assert first.json()["session"]["id"] == again.json()["session"]["id"]
    with Local() as s:
        assert s.query(ScanSession).filter(ScanSession.client_request_id == "req-abc-123456").count() == 1


def test_without_a_request_id_each_scan_is_its_own_record(env):
    client, Local = env
    body = {"farm_id": 1, "scan_type": "WEBCAM"}
    a = client.post("/api/scan-sessions/", json=body, headers={"X-Test-User": "1"}).json()["session"]["id"]
    b = client.post("/api/scan-sessions/", json=body, headers={"X-Test-User": "1"}).json()["session"]["id"]
    assert a != b


def test_batch_id_groups_scans_without_merging_them(env):
    client, _ = env
    body = {"farm_id": 1, "scan_type": "WEBCAM", "batch_id": "batch-0001-abcd"}
    a = client.post("/api/scan-sessions/", json=body, headers={"X-Test-User": "1"}).json()["session"]
    b = client.post("/api/scan-sessions/", json=body, headers={"X-Test-User": "1"}).json()["session"]
    assert a["batch_id"] == b["batch_id"] == "batch-0001-abcd" and a["id"] != b["id"]


def test_malformed_ids_are_rejected(env):
    client, _ = env
    r = client.post("/api/scan-sessions/", json={"farm_id": 1, "scan_type": "WEBCAM", "client_request_id": "../../etc"},
                    headers={"X-Test-User": "1"})
    assert r.status_code == 422


# ---------------------------------------------------------------- farms
def test_a_farm_that_is_not_yours_looks_like_it_does_not_exist(env):
    client, _ = env
    assert client.get("/api/farms/2", headers={"X-Test-User": "1"}).status_code == 404
    assert client.get("/api/farms/1", headers={"X-Test-User": "1"}).status_code == 200
    assert [f["id"] for f in client.get("/api/farms/", headers={"X-Test-User": "1"}).json()] == [1]


# ---------------------------------------------------------------- chicken images
def test_chicken_images_are_owner_scoped(env):
    client, Local = env
    h = {"X-Test-User": "1"}
    assert client.get("/api/chicken-images/200", headers=h).status_code == 404
    assert client.get("/api/chicken-images/chicken/20", headers=h).status_code == 404
    assert [i["id"] for i in client.get("/api/chicken-images/", headers=h).json()] == [100]
    assert client.delete("/api/chicken-images/200", headers=h).status_code == 404
    with Local() as s:
        assert s.get(ChickenImage, 200) is not None


def test_a_chicken_image_cannot_point_outside_static_and_cannot_delete_outside_files(env, tmp_path):
    client, Local = env
    h = {"X-Test-User": "1"}
    for bad in ("../../.env", "/etc/passwd", "static/../../.env", "http://evil/x.jpg"):
        r = client.post("/api/chicken-images/", json={"detected_chicken_id": 10, "image_type": "FRONT", "image_url": bad}, headers=h)
        assert r.status_code == 400, bad
    # Even a row that somehow holds an outside path never removes that file.
    outside = tmp_path / "keep.txt"
    outside.write_text("x")
    with Local() as s:
        s.add(ChickenImage(id=300, detected_chicken_id=10, image_type="FRONT", image_url=str(outside)))
        s.commit()
    assert client.delete("/api/chicken-images/300", headers=h).status_code in (200, 204)
    assert outside.exists()


# ---------------------------------------------------------------- notifications / activity logs
def test_notifications_are_private(env):
    client, _ = env
    h = {"X-Test-User": "1"}
    assert client.get("/api/notifications/user/2", headers=h).status_code == 403
    assert client.get("/api/notifications/2", headers=h).status_code == 404
    assert client.put("/api/notifications/2/read", json={"is_read": True}, headers=h).status_code == 404
    assert client.delete("/api/notifications/2", headers=h).status_code == 404
    assert client.post("/api/notifications/", json={"user_id": 2, "title": "spam", "message": "x"}, headers=h).status_code == 403
    assert [n["id"] for n in client.get("/api/notifications/", headers=h).json()] == [1]


def test_activity_logs_are_private(env):
    client, _ = env
    h = {"X-Test-User": "1"}
    assert client.get("/activity-logs/user/2", headers=h).status_code == 403
    assert client.get("/activity-logs/2", headers=h).status_code == 404
    assert client.delete("/activity-logs/2", headers=h).status_code == 404
    assert client.post("/activity-logs/", json={"user_id": 2, "action": "forged"}, headers=h).status_code == 403


# ---------------------------------------------------------------- research review
def test_research_samples_of_another_farmer_cannot_be_reviewed(env):
    client, Local = env
    from models.research_sample import ResearchSample
    with Local() as s:
        s.add(ResearchSample(id=5, detected_chicken_id=20, scan_session_id=2, farm_id=2, user_id=2, review_status="PENDING",
                             eligibility_status="INELIGIBLE"))
        s.commit()
    r = client.post("/api/research/samples/5/review", json={"decision": "ACCEPTED"}, headers={"X-Test-User": "1"})
    assert r.status_code == 404
    with Local() as s:
        assert s.get(ResearchSample, 5).review_status == "PENDING"
    assert client.get("/api/research/samples/5/history", headers={"X-Test-User": "1"}).status_code == 404
    assert client.get("/api/research/samples/by-chickens?ids=20", headers={"X-Test-User": "1"}).json()["samples"] == []


# ---------------------------------------------------------------- scan summaries (dashboard / history numbers)
def test_scan_summaries_are_owner_scoped(env):
    client, Local = env
    h = {"X-Test-User": "1"}
    assert client.get("/api/scan-summaries/2", headers=h).status_code == 404
    assert client.get("/api/scan-summaries/1", headers=h).status_code == 200
    assert client.get("/api/scan-summaries/session/2", headers=h).status_code == 404
    assert [s["id"] for s in client.get("/api/scan-summaries/", headers=h).json()] == [1]
    assert client.put("/api/scan-summaries/2", json={"remarks": "tampered"}, headers=h).status_code == 404
    assert client.delete("/api/scan-summaries/2", headers=h).status_code == 404
    assert client.post("/api/scan-summaries/generate/2", headers=h).status_code == 404
    assert client.post("/api/scan-summaries/", json={"scan_session_id": 2}, headers=h).status_code == 404
    with Local() as s:
        assert s.get(ScanSummary, 2).remarks is None


# ---------------------------------------------------------------- manual logging is removed; history stays readable
def test_manual_log_writes_are_gone_but_history_is_still_readable(env):
    client, Local = env
    from models.journal_entry import JournalEntry
    with Local() as s:
        s.add(JournalEntry(id=1, user_id=1, farm_id=1, scan_session_id=1, title="old", content="historic note"))
        s.commit()
    from routes import journal_entry_route
    client.app.include_router(journal_entry_route.router)
    h = {"X-Test-User": "1"}
    body = {"farm_id": 1, "scan_session_id": 1, "title": "t", "content": "new"}
    assert client.post("/api/journal-entries/", json=body, headers=h).status_code == 410
    assert client.put("/api/journal-entries/1", json={"content": "edited"}, headers=h).status_code == 410
    assert client.delete("/api/journal-entries/1", headers=h).status_code == 410
    assert [e["content"] for e in client.get("/api/journal-entries/", headers=h).json()] == ["historic note"]
    with Local() as s:
        assert s.query(JournalEntry).count() == 1 and s.get(JournalEntry, 1).content == "historic note"
