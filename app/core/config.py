from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LOCAL_JWT_SECRET = "change-me-local-only"
LOCAL_CORS_ORIGINS = ",".join(
    f"http://{host}:{port}" for host in ("127.0.0.1", "localhost") for port in (5173, 5174, 5180)
)


class Settings(BaseSettings):
    environment: str = "local"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/job_tracker"
    jwt_secret: str = LOCAL_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    # Comma-separated list, e.g. "https://my-app.vercel.app,http://localhost:5173".
    cors_origins: str = LOCAL_CORS_ORIGINS

    # hide_input_in_errors keeps secrets (JWT_SECRET, DATABASE_URL password) out of logs.
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", hide_input_in_errors=True
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @model_validator(mode="after")
    def require_real_secret_outside_local(self) -> "Settings":
        # Anyone who knows the default secret could forge tokens, so a deployed
        # service must refuse to start with it.
        if self.environment != "local" and (
            self.jwt_secret == LOCAL_JWT_SECRET or len(self.jwt_secret) < 32
        ):
            raise ValueError("JWT_SECRET must be set to a random value of at least 32 characters")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
