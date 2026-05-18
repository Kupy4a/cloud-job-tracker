from jose import JWTError

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash_is_not_plaintext_and_verifies():
    hashed = hash_password("secret-password")

    assert hashed != "secret-password"
    assert verify_password("secret-password", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_create_and_decode_access_token():
    token = create_access_token(subject="user-id-123")

    payload = decode_access_token(token)

    assert payload["sub"] == "user-id-123"
    assert "exp" in payload


def test_decode_invalid_access_token_raises_jwt_error():
    try:
        decode_access_token("not-a-valid-token")
    except JWTError:
        pass
    else:
        raise AssertionError("Invalid token must raise JWTError")
