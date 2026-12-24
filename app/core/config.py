"""Application configuration and environment validation."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated ATLAS application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_name: str = Field(
        default="ATLAS AI Agent Assistant",
        min_length=1,
    )

    app_env: Literal[
        "local",
        "development",
        "testing",
        "staging",
        "production",
    ] = "local"

    app_version: str = Field(
        default="0.1.0",
        min_length=1,
    )

    debug: bool = False

    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ] = "INFO"

    api_prefix: str = Field(
        default="/api/v1",
        pattern=r"^/[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)*$",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
