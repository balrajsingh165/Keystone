"""The one place that reads configuration from the environment (PY-014)."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Service configuration. Every value comes from the environment or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_path: str = ":memory:"
    scoring_url: str = "http://localhost:8091/score"
    scoring_api_token: SecretStr | None = None
    kyc_url: str = "http://localhost:8092"
    kyc_api_token: SecretStr | None = None
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings object."""
    return Settings()
