from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from utils.password_policy import enforce_password_policy, password_policy_errors
from services.user_service import UserService, _hash_token


def test_weak_passwords_rejected():
    for weak in ["", "abc", "password", "Password1", "password1!", "PASSWORD1!", "Password!"]:
        assert password_policy_errors(weak), weak


def test_common_and_personal_passwords_rejected():
    assert password_policy_errors("Password123!")
    assert password_policy_errors("Ryanfarm9!", fullname="Ryan Cruz")
    assert password_policy_errors("Xjuan.d1!Q", email="juan.d1@example.com")


def test_strong_password_accepted():
    assert password_policy_errors("Tq7!mLp2#zR", email="a@b.com", fullname="Ryan Cruz") == []


def test_too_long_password_rejected():
    assert password_policy_errors("Aa1!" + "x" * 80)


def test_enforce_raises_422():
    with pytest.raises(HTTPException) as exc:
        enforce_password_policy("weak")
    assert exc.value.status_code == 422


class FakeQuery:
    def __init__(self, user):
        self.user = user
        self.hash = None

    def filter(self, cond):
        self.hash = cond.right.value
        return self

    def first(self):
        if self.user and self.user.email_verification_token_hash == self.hash:
            return self.user
        return None


class FakeDB:
    def __init__(self, user):
        self.user = user

    def query(self, _model):
        return FakeQuery(self.user)

    def commit(self):
        pass

    def refresh(self, _obj):
        pass


def _user():
    return SimpleNamespace(
        email_verified_at=None,
        email_verification_token_hash=None,
        email_verification_expiry=None,
        email_verification_sent_at=None,
    )


def test_verification_token_roundtrip_and_single_use():
    user = _user()
    db = FakeDB(user)
    token = UserService.create_email_verification_token(db, user)
    assert user.email_verification_token_hash == _hash_token(token) != token

    UserService.verify_email_token(db, token)
    assert user.email_verified_at is not None

    with pytest.raises(HTTPException):
        UserService.verify_email_token(db, token)


def test_expired_and_wrong_tokens_rejected():
    user = _user()
    db = FakeDB(user)
    token = UserService.create_email_verification_token(db, user)
    with pytest.raises(HTTPException):
        UserService.verify_email_token(db, "wrong-token")

    user.email_verification_expiry = datetime.now(timezone.utc) - timedelta(seconds=1)
    with pytest.raises(HTTPException):
        UserService.verify_email_token(db, token)
    assert user.email_verified_at is None


def test_resend_cooldown():
    user = _user()
    assert UserService.can_resend_verification(user)
    user.email_verification_sent_at = datetime.now(timezone.utc)
    assert not UserService.can_resend_verification(user)


def test_change_password_flow():
    from utils.security import hash_password, verify_password

    user = SimpleNamespace(
        id=1, email="a@b.com", fullname="Ryan Cruz", username="rc",
        password=hash_password("Old!Passw0rd#1"), reset_token="X", reset_token_expiry=None,
    )

    class DB(FakeDB):
        def query(self, _model):
            class Q:
                def filter(_s, *_a):
                    return _s
                def first(_s):
                    return user
            return Q()

    db = DB(user)

    with pytest.raises(HTTPException) as exc:
        UserService.change_password(db, 1, "wrong", "Tq7!mLp2#zR")
    assert exc.value.status_code == 400

    with pytest.raises(HTTPException) as exc:
        UserService.change_password(db, 1, "Old!Passw0rd#1", "Old!Passw0rd#1")
    assert exc.value.status_code == 400

    with pytest.raises(HTTPException) as exc:
        UserService.change_password(db, 1, "Old!Passw0rd#1", "weak")
    assert exc.value.status_code == 422

    UserService.change_password(db, 1, "Old!Passw0rd#1", "Tq7!mLp2#zR")
    assert verify_password("Tq7!mLp2#zR", user.password)
    assert user.reset_token is None
