from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jwt
import pytest
from fastapi.security import HTTPAuthorizationCredentials

from app.core.config import settings
from app.core.dependencies import (
    ForbiddenException,
    get_current_user,
    require_roles,
)
from app.core.exceptions import UnauthorizedException
from app.modules.auth.models import UserRole
from app.modules.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_verification() -> None:
    password = "correct-horse-battery-staple"
    encoded = hash_password(password)

    assert encoded != password
    assert verify_password(password, encoded)
    assert not verify_password("incorrect-password", encoded)


def test_access_token_contains_subject_role_and_expiry() -> None:
    token = create_access_token(42, UserRole.CLIENT_EXPEDITEUR.value)
    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == UserRole.CLIENT_EXPEDITEUR.value
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()


@pytest.mark.parametrize("token", ["not-a-jwt", "", "a.b.c"])
def test_decode_access_token_rejects_invalid_token(token: str) -> None:
    with pytest.raises(jwt.PyJWTError):
        decode_access_token(token)


def test_decode_access_token_rejects_expired_token() -> None:
    token = jwt.encode(
        {
            "sub": "42",
            "role": UserRole.GESTIONAIRE.value,
            "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


@pytest.mark.parametrize("credentials", [None, HTTPAuthorizationCredentials(scheme="Basic", credentials="token")])
def test_get_current_user_rejects_missing_or_non_bearer_credentials(credentials) -> None:
    with pytest.raises(UnauthorizedException):
        get_current_user(credentials=credentials, db=object())


@pytest.mark.parametrize("user", [None, SimpleNamespace(is_active=False)])
def test_get_current_user_rejects_missing_or_inactive_user(monkeypatch, user) -> None:
    token = create_access_token(5, UserRole.GESTIONAIRE.value)

    class FakeAuthRepository:
        def __init__(self, db):
            pass

        def get_by_id(self, user_id: int):
            assert user_id == 5
            return user

    monkeypatch.setattr("app.core.dependencies.AuthRepository", FakeAuthRepository)
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

    with pytest.raises(UnauthorizedException):
        get_current_user(credentials=credentials, db=object())


def test_get_current_user_returns_active_user(monkeypatch) -> None:
    user = SimpleNamespace(is_active=True, role=UserRole.GESTIONAIRE)

    class FakeAuthRepository:
        def __init__(self, db):
            pass

        def get_by_id(self, user_id: int):
            assert user_id == 9
            return user

    monkeypatch.setattr("app.core.dependencies.AuthRepository", FakeAuthRepository)
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token(9, UserRole.GESTIONAIRE.value),
    )

    assert get_current_user(credentials=credentials, db=object()) is user


def test_require_roles_allows_expected_role_and_forbids_other_role() -> None:
    manager = SimpleNamespace(role=UserRole.GESTIONAIRE)
    client_user = SimpleNamespace(role=UserRole.CLIENT_EXPEDITEUR)
    manager_guard = require_roles(UserRole.GESTIONAIRE)

    assert manager_guard(current_user=manager) is manager
    with pytest.raises(ForbiddenException) as error:
        manager_guard(current_user=client_user)
    assert error.value.status_code == 403
