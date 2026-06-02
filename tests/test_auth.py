import jwt
import pytest
from fastapi import HTTPException

from gateway.auth import (
    authenticate_user,
    create_access_token,
    decode_access_token,
    resolve_user_from_header,
)
from gateway.config import settings


class TestAuth:
    def test_authenticate_valid_user(self):
        user = authenticate_user("admin", "admin123")
        assert user is not None
        assert user["username"] == "admin"
        assert user["role"] == "admin"

    def test_authenticate_invalid_password(self):
        assert authenticate_user("admin", "wrong") is None

    def test_authenticate_unknown_user(self):
        assert authenticate_user("nobody", "pass") is None

    def test_create_and_decode_token(self):
        token = create_access_token({"sub": "admin", "role": "admin"})
        payload = decode_access_token(token)
        assert payload["sub"] == "admin"
        assert payload["role"] == "admin"

    def test_decode_invalid_token(self):
        with pytest.raises(HTTPException) as exc:
            decode_access_token("invalid.token.here")
        assert exc.value.status_code == 401

    def test_resolve_user_from_header(self):
        token = create_access_token({"sub": "user", "role": "user"})
        user = resolve_user_from_header(f"Bearer {token}")
        assert user["username"] == "user"

    def test_resolve_user_missing_header(self):
        with pytest.raises(HTTPException) as exc:
            resolve_user_from_header(None)
        assert exc.value.status_code == 401

    def test_expired_token(self):
        token = jwt.encode(
            {"sub": "admin", "exp": 0},
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm,
        )
        with pytest.raises(HTTPException):
            decode_access_token(token)
