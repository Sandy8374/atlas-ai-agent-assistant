"""Unit tests for ATLAS database configuration."""

import os

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings


@pytest.fixture(autouse=True)
def isolate_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Prevent local environment variables from affecting tests."""
    for key in tuple(os.environ):
        if key.lower() in Settings.model_fields:
            monkeypatch.delenv(key)


def test_database_defaults() -> None:
    """Verify approved database configuration defaults."""
    settings = Settings(_env_file=None)

    assert settings.postgres_host == "127.0.0.1"
    assert settings.postgres_port == 5433
    assert settings.postgres_db == "atlas_db"
    assert settings.postgres_user == "atlas_user"
    assert settings.db_pool_size == 5
    assert settings.db_max_overflow == 0
    assert settings.db_pool_timeout == 2.0
    assert settings.db_connect_timeout == 2
    assert settings.db_readiness_timeout == 5.0


def test_database_url_preserves_special_characters() -> None:
    """Verify special characters in synthetic passwords are preserved."""
    password = "synthetic@password:/#?%"

    settings = Settings(
        _env_file=None,
        postgres_password=SecretStr(password),
    )

    url = settings.get_database_url()

    assert url.drivername == "postgresql+psycopg"
    assert url.username == "atlas_user"
    assert url.password == password
    assert url.database == "atlas_db"
    assert password not in str(settings)
    assert password not in str(url)


def test_database_url_override_takes_precedence() -> None:
    """Verify DATABASE_URL overrides individual connection settings."""
    settings = Settings(
        _env_file=None,
        postgres_host="127.0.0.1",
        postgres_port=5433,
        database_url=SecretStr(
            "postgresql+psycopg://test_user:synthetic-password@localhost:5434/test_db"
        ),
    )

    url = settings.get_database_url()

    assert url.host == "localhost"
    assert url.port == 5434
    assert url.database == "test_db"
    assert url.username == "test_user"


@pytest.mark.parametrize(
    ("database_url", "message"),
    [
        ("not-a-url", "Invalid database URL configuration"),
        (
            "sqlite+aiosqlite:///:memory:",
            "Database URL must use postgresql",
        ),
    ],
)
def test_invalid_database_url(
    database_url: str,
    message: str,
) -> None:
    """Reject malformed URLs and unsupported database drivers."""
    settings = Settings(
        _env_file=None,
        database_url=SecretStr(database_url),
    )

    with pytest.raises(ValueError, match=message):
        settings.get_database_url()


@pytest.mark.parametrize("password", [None, ""])
def test_missing_database_password(
    password: str | None,
) -> None:
    """Reject missing or empty PostgreSQL passwords."""
    settings = Settings(
        _env_file=None,
        postgres_password=(SecretStr(password) if password is not None else None),
    )

    with pytest.raises(
        ValueError,
        match="PostgreSQL password is not configured",
    ):
        settings.get_database_url()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("postgres_port", 0),
        ("postgres_port", 65536),
        ("db_pool_size", 0),
        ("db_max_overflow", -1),
        ("db_pool_timeout", 0),
        ("db_connect_timeout", 1),
        ("db_readiness_timeout", 0),
        ("db_readiness_timeout", float("inf")),
    ],
)
def test_invalid_database_settings(
    field: str,
    value: int | float,
) -> None:
    """Reject invalid database configuration boundaries."""
    with pytest.raises(ValidationError) as error:
        Settings(
            _env_file=None,
            **{field: value},
        )

    assert error.value.errors()[0]["loc"] == (field,)
