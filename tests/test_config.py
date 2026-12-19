import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_have_safe_local_defaults():
    settings = Settings()

    assert settings.environment == "local"
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 60


def test_cors_origins_are_read_from_comma_separated_env(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://tracker.example.com, http://localhost:5173")

    settings = Settings()

    assert settings.cors_origin_list == ["https://tracker.example.com", "http://localhost:5173"]


def test_deployed_settings_reject_default_jwt_secret(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")

    with pytest.raises(ValidationError, match="JWT_SECRET"):
        Settings()


def test_deployed_settings_reject_short_jwt_secret(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("JWT_SECRET", "too-short")

    with pytest.raises(ValidationError, match="JWT_SECRET"):
        Settings()


def test_deployed_settings_accept_long_random_secret(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("JWT_SECRET", "x" * 48)

    assert Settings().environment == "production"


def test_settings_errors_do_not_leak_secret_values(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("JWT_SECRET", "leaky-secret")

    with pytest.raises(ValidationError) as error:
        Settings()

    assert "leaky-secret" not in str(error.value)
