"""Asynchronous database engine, sessions, and readiness management."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings


class Database:
    """Manage ATLAS database connections and sessions."""

    def __init__(self, settings: Settings) -> None:
        """Initialize the database engine and session factory."""

        self.engine: AsyncEngine = create_async_engine(
            settings.get_database_url(),
            pool_size=settings.db_pool_size,
            max_overflow=settings.db_max_overflow,
            pool_timeout=settings.db_pool_timeout,
            pool_pre_ping=True,
            connect_args={
                "connect_timeout": settings.db_connect_timeout,
            },
            echo=False,
            hide_parameters=True,
        )

        self._session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

        self._readiness_timeout = settings.db_readiness_timeout

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        """Provide an independent database session."""

        async with self._session_factory() as session:
            yield session

    async def is_ready(self) -> bool:
        """Check database connectivity using a lightweight query."""

        try:
            async with asyncio.timeout(self._readiness_timeout):
                async with self.engine.connect() as connection:
                    result = await connection.execute(text("SELECT 1"))

                    return bool(result.scalar_one() == 1)

        except (SQLAlchemyError, OSError, TimeoutError):
            return False

    async def dispose(self) -> None:
        """Dispose of pooled database connections."""

        await self.engine.dispose()
