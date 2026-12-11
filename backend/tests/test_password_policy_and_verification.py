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


def _user():
    return SimpleNamespace(
        email_verified_at=None,
        email_verification_token_hash=None,
        email_verification_expiry=None,
        email_verification_sent_at=None,
    )


class _Commitless:
    def commit(self):
        pass

    def refresh(self, _obj):
        pass

    def __init__(self, user=None):
        self.user = user


FakeDB = _Commitless


def test_token_is_stored_hashed_and_differs_from_the_link_token():
    user = _user()
    token = UserService.create_email_verification_token(_Commitless(), user)
    assert user.email_verification_token_hash == _hash_token(token) != token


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
