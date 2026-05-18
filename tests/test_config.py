from app.core.config import Settings


def test_settings_have_safe_local_defaults():
    settings = Settings()

    assert settings.environment == "local"
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 60
