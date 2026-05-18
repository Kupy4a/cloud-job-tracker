from pydantic import ValidationError

from app.schemas.auth import LoginRequest, Token, UserCreate
from app.schemas.user import UserRead


def test_user_create_validates_email_and_password_fields():
    user = UserCreate(
        email="user@example.com",
        password="strong-password",
        full_name="Test User",
    )

    assert user.email == "user@example.com"
    assert user.password == "strong-password"
    assert user.full_name == "Test User"


def test_user_create_rejects_invalid_email():
    try:
        UserCreate(email="not-an-email", password="strong-password", full_name="Test User")
    except ValidationError:
        pass
    else:
        raise AssertionError("Invalid email must raise ValidationError")


def test_login_request_and_token_shapes():
    login = LoginRequest(email="user@example.com", password="strong-password")
    token = Token(access_token="abc", token_type="bearer")

    assert login.email == "user@example.com"
    assert token.access_token == "abc"
    assert token.token_type == "bearer"


def test_user_read_is_from_attributes_compatible():
    assert UserRead.model_config["from_attributes"] is True
