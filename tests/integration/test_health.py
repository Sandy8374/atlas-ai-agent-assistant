"""Integration tests for ATLAS application health endpoints."""

import asyncio
import os
from pathlib import Path
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.db.session import Database
from app.main import create_app

requires_postgresql = pytest.mark.skipif(
    os.getenv("ATLAS_RUN_DB_INTEGRATION") != "1",
    reason="Real PostgreSQL integration tests require explicit opt-in.",
)


@pytest.fixture
def isolate_environment(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Prevent local configuration from affecting isolated health tests."""
    for key in tuple(os.environ):
        if key.lower() in Settings.model_fields:
            monkeypatch.delenv(key, raising=False)

    monkeypatch.chdir(tmp_path)


@pytest.fixture
def isolated_settings(
    isolate_environment: None,
) -> Settings:
    """Provide synthetic configuration for isolated health tests."""
    return Settings(
        app_env="testing",
        debug=False,
        database_url=SecretStr(
            "postgresql+psycopg://atlas_test:synthetic-password@127.0.0.1:5433/atlas_db"
        ),
    )


@pytest.fixture
def real_database_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> Settings:
    """Load and verify isolated local PostgreSQL configuration."""
    monkeypatch.delenv("PGHOSTADDR", raising=False)
    monkeypatch.delenv("PGSERVICE", raising=False)
    monkeypatch.delenv("PGSERVICEFILE", raising=False)

    settings = Settings()
    url = settings.get_database_url()

    if (
        url.host != "127.0.0.1"
        or url.port != 5433
        or url.database != "atlas_db"
        or url.username != "atlas_user"
        or bool(url.query)
    ):
        pytest.fail(
            "Health integration tests require local ATLAS PostgreSQL "
            "without connection URL query overrides."
        )

    return settings


def _create_test_client(app: FastAPI) -> TestClient:
    """Create a Windows-compatible application test client."""
    return TestClient(
        app,
        backend_options={
            "loop_factory": asyncio.SelectorEventLoop,
        },
    )


def test_liveness_does_not_check_database(
    isolated_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify liveness is independent of database readiness."""
    readiness_mock = AsyncMock(return_value=False)

    monkeypatch.setattr(
        Database,
        "is_ready",
        readiness_mock,
    )

    app = create_app(isolated_settings)

    with _create_test_client(app) as client:
        response = client.get("/health/live")

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "ok"}

        readiness_mock.assert_not_called()


def test_readiness_when_database_is_unavailable(
    isolated_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify an unavailable database produces HTTP 503."""
    readiness_mock = AsyncMock(return_value=False)

    monkeypatch.setattr(
        Database,
        "is_ready",
        readiness_mock,
    )

    app = create_app(isolated_settings)

    with _create_test_client(app) as client:
        readiness_response = client.get("/health/ready")
        liveness_response = client.get("/health/live")

        assert readiness_response.status_code == (status.HTTP_503_SERVICE_UNAVAILABLE)
        assert readiness_response.json() == {"status": "not_ready"}

        assert liveness_response.status_code == status.HTTP_200_OK
        assert liveness_response.json() == {"status": "ok"}

        readiness_mock.assert_awaited_once()


def test_health_when_database_configuration_is_missing(
    isolate_environment: None,
) -> None:
    """Verify missing database configuration does not break liveness."""
    settings = Settings(
        app_env="testing",
        debug=False,
        database_url=None,
        postgres_password=None,
    )

    app = create_app(settings)

    with _create_test_client(app) as client:
        assert app.state.database is None

        readiness_response = client.get("/health/ready")
        liveness_response = client.get("/health/live")

        assert readiness_response.status_code == (status.HTTP_503_SERVICE_UNAVAILABLE)
        assert readiness_response.json() == {"status": "not_ready"}

        assert liveness_response.status_code == status.HTTP_200_OK
        assert liveness_response.json() == {"status": "ok"}


@requires_postgresql
def test_readiness_with_real_postgresql(
    real_database_settings: Settings,
) -> None:
    """Verify application readiness against real PostgreSQL."""
    app = create_app(real_database_settings)

    assert app.state.database is None

    with _create_test_client(app) as client:
        assert app.state.database is not None

        readiness_response = client.get("/health/ready")
        liveness_response = client.get("/health/live")

        assert readiness_response.status_code == status.HTTP_200_OK
        assert readiness_response.json() == {"status": "ready"}

        assert liveness_response.status_code == status.HTTP_200_OK
        assert liveness_response.json() == {"status": "ok"}

    assert app.state.database is None


@requires_postgresql
def test_health_with_invalid_database_credentials(
    real_database_settings: Settings,
) -> None:
    """Verify unusable database credentials do not break liveness."""
    invalid_url = real_database_settings.get_database_url().set(
        username=f"atlas_invalid_{uuid4().hex}",
        password="synthetic-invalid-password",
    )

    settings = real_database_settings.model_copy(
        update={
            "database_url": SecretStr(invalid_url.render_as_string(hide_password=False)),
        }
    )

    app = create_app(settings)

    with _create_test_client(app) as client:
        readiness_response = client.get("/health/ready")
        liveness_response = client.get("/health/live")

        assert readiness_response.status_code == (status.HTTP_503_SERVICE_UNAVAILABLE)
        assert readiness_response.json() == {"status": "not_ready"}

        assert liveness_response.status_code == status.HTTP_200_OK
        assert liveness_response.json() == {"status": "ok"}
