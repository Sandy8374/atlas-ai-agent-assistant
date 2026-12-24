"""ATLAS FastAPI application factory and entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import Settings, get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown."""
    yield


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

    @app.get("/health/live", tags=["Health"])
    async def liveness() -> dict[str, str]:
        """Report whether the application is alive."""
        return {"status": "ok"}

    return app


app = create_app()
