"""Integration tests for the ATLAS application factory and HTTP endpoints."""

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Import the application factory after test isolation."""
    from app.main import create_app as factory

    return factory(settings)


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def isolate_settings(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> Iterator[None]:
    """Isolate application tests from local configuration."""
    for field_name in Settings.model_fields:
        for env_name in tuple(os.environ):
            if env_name.lower() == field_name.lower():
                monkeypatch.delenv(env_name, raising=False)

    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Provide a test client with application lifespan management."""
    settings = Settings(app_env="testing")
    application = create_app(settings)

    with TestClient(application) as test_client:
        yield test_client


def test_create_app_returns_fastapi_instance() -> None:
    application = create_app()

    assert isinstance(application, FastAPI)


def test_application_metadata() -> None:
    application = create_app()

    assert application.title == "ATLAS AI Agent Assistant"
    assert application.version == "0.1.0"
    assert application.debug is False


def test_application_factory_creates_independent_instances() -> None:
    first = create_app()
    second = create_app()

    assert first is not second


def test_application_uses_injected_settings() -> None:
    settings = Settings(
        app_name="ATLAS Test Application",
        app_version="2.0.0",
        debug=True,
    )

    application = create_app(settings)

    assert application.title == "ATLAS Test Application"
    assert application.version == "2.0.0"
    assert application.debug is True


def test_application_state_contains_settings() -> None:
    settings = Settings(app_env="testing")
    application = create_app(settings)

    assert application.state.settings is settings


def test_liveness_endpoint(client: TestClient) -> None:
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["content-type"].startswith("application/json")


@pytest.mark.parametrize(
    "path",
    ["/docs", "/redoc", "/openapi.json"],
)
def test_local_documentation_is_available(path: str) -> None:
    application = create_app(Settings(app_env="local"))

    with TestClient(application) as test_client:
        response = test_client.get(path)

    assert response.status_code == 200


@pytest.mark.parametrize(
    "path",
    ["/docs", "/redoc", "/openapi.json"],
)
def test_production_documentation_is_disabled(path: str) -> None:
    application = create_app(Settings(app_env="production"))

    with TestClient(application) as test_client:
        response = test_client.get(path)

    assert response.status_code == 404


def test_production_liveness_remains_available() -> None:
    application = create_app(Settings(app_env="production"))

    with TestClient(application) as test_client:
        response = test_client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unknown_endpoint_returns_not_found(
    client: TestClient,
) -> None:
    response = client.get("/unknown")

    assert response.status_code == 404


def test_unsupported_http_method(
    client: TestClient,
) -> None:
    response = client.post("/health/live")

    assert response.status_code == 405


def test_application_import_without_ai_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    credential_names = {
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_SESSION_TOKEN",
        "PINECONE_API_KEY",
        "OPENAI_API_KEY",
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
        "ANTHROPIC_API_KEY",
    }

    for env_name in tuple(os.environ):
        if env_name.upper() in credential_names:
            monkeypatch.delenv(env_name, raising=False)

    monkeypatch.setenv("PYTHONPATH", str(PROJECT_ROOT))

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.main import app; print(app.title)",
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "ATLAS AI Agent Assistant" in result.stdout


def test_application_import_rejects_invalid_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_ENV", "invalid")
    monkeypatch.setenv("PYTHONPATH", str(PROJECT_ROOT))

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.main import app",
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode != 0
    assert "ValidationError" in result.stderr
    assert "app_env" in result.stderr
