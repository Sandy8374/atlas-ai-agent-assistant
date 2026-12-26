"""Application configuration and environment validation."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError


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

    postgres_host: str = Field(
        default="127.0.0.1",
        min_length=1,
    )

    postgres_port: int = Field(
        default=5433,
        ge=1,
        le=65535,
    )

    postgres_db: str = Field(
        default="atlas_db",
        min_length=1,
    )

    postgres_user: str = Field(
        default="atlas_user",
        min_length=1,
    )

    postgres_password: SecretStr | None = Field(
        default=None,
        repr=False,
    )

    database_url: SecretStr | None = Field(
        default=None,
        repr=False,
    )

    db_pool_size: int = Field(
        default=5,
        ge=1,
    )

    db_max_overflow: int = Field(
        default=0,
        ge=0,
    )

    db_pool_timeout: float = Field(
        default=2.0,
        gt=0,
        allow_inf_nan=False,
    )

    db_connect_timeout: int = Field(
        default=2,
        ge=2,
    )

    db_readiness_timeout: float = Field(
        default=5.0,
        gt=0,
        allow_inf_nan=False,
    )

    def get_database_url(self) -> URL:
        """Return the validated PostgreSQL connection URL."""

        if self.database_url is not None:
            try:
                url = make_url(self.database_url.get_secret_value())
            except (ArgumentError, ValueError):
                raise ValueError("Invalid database URL configuration.") from None

            if url.drivername != "postgresql+psycopg":
                raise ValueError("Database URL must use postgresql+psycopg.")

            return url

        if self.postgres_password is None or not self.postgres_password.get_secret_value():
            raise ValueError("PostgreSQL password is not configured.")

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
