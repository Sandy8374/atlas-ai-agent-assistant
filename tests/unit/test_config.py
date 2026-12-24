"""Unit tests for ATLAS application configuration."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings, get_settings


@pytest.fixture(autouse=True)
def isolate_settings(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> Iterator[None]:
    """Isolate configuration tests from the local environment."""
    for field_name in Settings.model_fields:
        for env_name in tuple(os.environ):
            if env_name.lower() == field_name.lower():
                monkeypatch.delenv(env_name, raising=False)

    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


def test_default_settings() -> None:
    settings = Settings()

    assert settings.app_name == "ATLAS AI Agent Assistant"
    assert settings.app_env == "local"
    assert settings.app_version == "0.1.0"
    assert settings.debug is False
    assert settings.log_level == "INFO"
    assert settings.api_prefix == "/api/v1"


def test_load_dotenv_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "APP_NAME=ATLAS Dotenv\nDEBUG=true\n",
        encoding="utf-8",
    )

    settings = Settings()

    assert settings.app_name == "ATLAS Dotenv"
    assert settings.debug is True


def test_environment_overrides_dotenv(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "APP_NAME=Dotenv Application\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("APP_NAME", "Environment Application")

    settings = Settings()

    assert settings.app_name == "Environment Application"


def test_constructor_overrides_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_NAME", "Environment Application")

    settings = Settings(app_name="Constructor Application")

    assert settings.app_name == "Constructor Application"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("true", True),
        ("false", False),
        ("1", True),
        ("0", False),
    ],
)
def test_boolean_conversion(
    monkeypatch: pytest.MonkeyPatch,
    value: str,
    expected: bool,
) -> None:
    monkeypatch.setenv("DEBUG", value)

    settings = Settings()

    assert settings.debug is expected


@pytest.mark.parametrize(
    ("env_name", "value", "field_name"),
    [
        ("APP_ENV", "invalid", "app_env"),
        ("DEBUG", "abc", "debug"),
        ("LOG_LEVEL", "INVALID", "log_level"),
        ("APP_NAME", "", "app_name"),
        ("APP_VERSION", "", "app_version"),
        ("API_PREFIX", "api/v1", "api_prefix"),
        ("API_PREFIX", "/api//v1", "api_prefix"),
        ("API_PREFIX", "/api/v1/", "api_prefix"),
    ],
)
def test_invalid_settings(
    monkeypatch: pytest.MonkeyPatch,
    env_name: str,
    value: str,
    field_name: str,
) -> None:
    monkeypatch.setenv(env_name, value)

    with pytest.raises(ValidationError) as exc_info:
        Settings()

    assert exc_info.value.errors()[0]["loc"] == (field_name,)


def test_unrelated_dotenv_values_are_ignored(
    tmp_path: Path,
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "PINECONE_API_KEY=\nAWS_REGION=eu-north-1\n",
        encoding="utf-8",
    )

    settings = Settings()

    assert settings.app_env == "local"
    assert "pinecone_api_key" not in settings.model_dump()


def test_get_settings_returns_cached_instance() -> None:
    first = get_settings()
    second = get_settings()

    assert first is second


def test_settings_cache_invalidation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first = get_settings()

    monkeypatch.setenv("APP_NAME", "Updated ATLAS")

    assert get_settings() is first

    get_settings.cache_clear()

    second = get_settings()

    assert second is not first
    assert second.app_name == "Updated ATLAS"
