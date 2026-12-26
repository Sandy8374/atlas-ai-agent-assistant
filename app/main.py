"""ATLAS FastAPI application factory and entry point."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import cast

from fastapi import FastAPI, Response, status
from sqlalchemy.exc import ArgumentError

from app.core.config import Settings, get_settings
from app.db.session import Database

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown."""

    settings = cast(Settings, app.state.settings)

    database: Database | None = None

    try:
        database = Database(settings)
    except (ValueError, ArgumentError):
        logger.warning(
            "Database configuration is unavailable or invalid. Application will remain unready."
        )

    app.state.database = database

    try:
        yield
    finally:
        try:
            if database is not None:
                await database.dispose()
        finally:
            app.state.database = None


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure an ATLAS application instance."""

    if settings is None:
        settings = get_settings()

    docs_enabled = settings.app_env in {
        "local",
        "development",
        "testing",
    }

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )

    app.state.settings = settings
    app.state.database = None

    @app.get("/health/live", tags=["Health"])
    async def liveness() -> dict[str, str]:
        """Report whether the application is alive."""

        return {"status": "ok"}

    @app.get(
        "/health/ready",
        tags=["Health"],
        responses={
            503: {"description": "Database unavailable"},
        },
    )
    async def readiness(response: Response) -> dict[str, str]:
        """Report whether required database connectivity is available."""

        database = cast(Database | None, app.state.database)

        if database is not None and await database.is_ready():
            return {"status": "ready"}

        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

        return {"status": "not_ready"}

    return app


app = create_app()
