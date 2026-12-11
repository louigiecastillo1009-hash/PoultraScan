"""Email verification signs the person in, once, and only for a legitimate unused token."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from utils.rate_limit import resend_limiter, verify_limiter


@pytest.fixture()
def env(monkeypatch):
    import sys
    import types

    # The real database module connects to MySQL on import; these tests use in-memory SQLite.
    stub = types.ModuleType("database.database")
    stub.get_db = lambda: None
    stub.SessionLocal = lambda: None
    monkeypatch.setitem(sys.modules, "database.database", stub)
    for name in [m for m in sys.modules if m.split(".")[0] in ("routes", "controllers") and m not in ("routes", "controllers")]:
        monkeypatch.delitem(sys.modules, name, raising=False)

    from database.base import Base
    get_db = stub.get_db
    import models.user  # noqa: F401  (register tables)
    from models.user import User
    from routes.auth_route import router
    from services.user_service import UserService
    from utils.security import hash_password
    from controllers import auth_controller

    # Nothing in these tests may send real email.
    monkeypatch.setattr(auth_controller.EmailService, "is_configured", staticmethod(lambda: False))
    monkeypatch.setattr(auth_controller, "_send_verification_email_task", lambda *a, **k: None)

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    app = FastAPI()
    app.include_router(router)

    def _db():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _db
    verify_limiter.reset()
    resend_limiter.reset()

    def make_user(name="farmer"):
        db = Session()
        user = User(fullname=name, username=name, email=f"{name}@example.com", password=hash_password("Tq7!mLp2#zR"))
        db.add(user)
        db.commit()
        token = UserService.create_email_verification_token(db, user)
        uid = user.id
        db.close()
        return uid, token

    class Env:
        client = TestClient(app, base_url="https://testserver")
        users = staticmethod(make_user)
        session = Session

    Env.User = User
    yield Env
    resend_limiter.reset()
    verify_limiter.reset()


def test_verifying_signs_the_user_in_without_a_password(env):
    uid, token = env.users()
    me_before = env.client.get("/api/auth/me")
    assert me_before.status_code == 401

    r = env.client.post("/api/auth/verify-email", json={"token": token})
    body = r.json()
    assert r.status_code == 200 and body["verified"] is True and body["session"] is True
    assert body["access_token"] and body["access_token"] != token       # a fresh session, not the link token
    assert "access_token" in r.cookies or "access_token" in r.headers.get("set-cookie", "")
    assert "HttpOnly" in r.headers["set-cookie"] and "Secure" in r.headers["set-cookie"]

    me = env.client.get("/api/auth/me")                                # cookie alone is enough
    assert me.status_code == 200 and me.json()["id"] == uid


def test_a_used_link_cannot_sign_anyone_in_again(env):
    _, token = env.users()
    assert env.client.post("/api/auth/verify-email", json={"token": token}).status_code == 200

    fresh = TestClient(env.client.app, base_url="https://testserver")    # another browser/device
    again = fresh.post("/api/auth/verify-email", json={"token": token})
    assert again.status_code == 400 and again.json()["code"] == "used"
    assert "set-cookie" not in again.headers and "access_token" not in again.json()
    assert fresh.get("/api/auth/me").status_code == 401


def test_invalid_and_expired_links_are_rejected_with_distinct_codes(env):
    uid, token = env.users()
    bad = env.client.post("/api/auth/verify-email", json={"token": "nope"})
    assert bad.status_code == 400 and bad.json()["code"] == "invalid" and "set-cookie" not in bad.headers

    db = env.session()
    db.query(env.User).filter_by(id=uid).update({"email_verification_expiry": datetime.now(timezone.utc) - timedelta(minutes=1)})
    db.commit()
    db.close()
    old = env.client.post("/api/auth/verify-email", json={"token": token})
    assert old.status_code == 400 and old.json()["code"] == "expired" and "set-cookie" not in old.headers

    db = env.session()
    assert db.get(env.User, uid).email_verified_at is None             # an expired link verifies nothing
    db.close()


def test_a_new_link_replaces_the_old_one(env):
    from services.user_service import UserService
    uid, old_token = env.users()
    db = env.session()
    UserService.create_email_verification_token(db, db.get(env.User, uid))
    db.close()
    assert env.client.post("/api/auth/verify-email", json={"token": old_token}).json()["code"] == "invalid"


def test_other_account_signed_in_is_never_switched_silently(env):
    a_id, a_token = env.users("alice")
    _, b_token = env.users("bob")
    assert env.client.post("/api/auth/verify-email", json={"token": a_token}).json()["session"] is True

    r = env.client.post("/api/auth/verify-email", json={"token": b_token})   # still signed in as alice
    body = r.json()
    assert body["verified"] is True and body["session"] is False and body["reason"] == "OTHER_ACCOUNT_SIGNED_IN"
    assert "access_token" not in body
    assert env.client.get("/api/auth/me").json()["id"] == a_id               # still alice


def test_session_failure_keeps_the_account_verified(env, monkeypatch):
    from controllers import auth_controller
    uid, token = env.users()
    monkeypatch.setattr(auth_controller, "_session_response", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    r = env.client.post("/api/auth/verify-email", json={"token": token})
    body = r.json()
    assert r.status_code == 200 and body["verified"] is True and body["session"] is False
    assert body["reason"] == "SESSION_FAILED" and "access_token" not in body and "boom" not in r.text
    db = env.session()
    assert db.get(env.User, uid).email_verified_at is not None
    db.close()


def test_simultaneous_verification_has_exactly_one_winner(env):
    from services.user_service import UserService, EmailVerificationError
    uid, token = env.users()
    first, second = env.session(), env.session()
    UserService.verify_email_token(first, token)
    with pytest.raises(EmailVerificationError) as exc:
        UserService.verify_email_token(second, token)
    assert exc.value.code == "used"
    first.close()
    second.close()


def test_unverified_accounts_cannot_log_in_and_have_no_session(env):
    env.users()
    r = env.client.post("/api/auth/login", json={"email": "farmer@example.com", "password": "Tq7!mLp2#zR"})
    assert r.status_code == 403
    assert env.client.get("/api/auth/me").status_code == 401


def test_resend_never_reveals_whether_an_email_exists_and_is_rate_limited(env):
    env.users()
    real = env.client.post("/api/auth/resend-verification", json={"email": "farmer@example.com"})
    ghost = env.client.post("/api/auth/resend-verification", json={"email": "nobody@example.com"})
    assert real.status_code == ghost.status_code == 200 and real.json() == ghost.json()

    codes = [env.client.post("/api/auth/resend-verification", json={"email": f"x{i}@example.com"}).status_code
             for i in range(10)]
    assert 429 in codes


def test_resend_cooldown_does_not_issue_a_second_link_inside_the_window(env):
    from services.user_service import UserService
    uid, token = env.users()
    env.client.post("/api/auth/resend-verification", json={"email": "farmer@example.com"})   # inside the 60 s cooldown
    assert env.client.post("/api/auth/verify-email", json={"token": token}).status_code == 200  # old link still the live one
