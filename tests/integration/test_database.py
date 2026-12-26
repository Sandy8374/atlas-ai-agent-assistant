"""Integration tests for ATLAS asynchronous database infrastructure."""

import asyncio
import os

import pytest
from sqlalchemy import text
from sqlalchemy.exc import TimeoutError as SQLAlchemyTimeoutError
from sqlalchemy.pool import AsyncAdaptedQueuePool

from app.core.config import Settings
from app.db.session import Database

pytestmark = pytest.mark.skipif(
    os.getenv("ATLAS_RUN_DB_INTEGRATION") != "1",
    reason="Real PostgreSQL integration tests require explicit opt-in.",
)


@pytest.fixture
def database_settings(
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
            "Database integration tests require local ATLAS PostgreSQL "
            "without connection URL query overrides."
        )

    return settings


def test_database_connectivity(database_settings: Settings) -> None:
    """Verify database readiness and execution of a real SQL query."""

    async def verify() -> None:
        database = Database(database_settings)

        try:
            assert await database.is_ready() is True

            async with database.session() as session:
                result = await session.execute(text("SELECT 1"))

                assert result.scalar_one() == 1

        finally:
            await database.dispose()

    asyncio.run(
        verify(),
        loop_factory=asyncio.SelectorEventLoop,
    )


def test_database_sessions_are_independent(
    database_settings: Settings,
) -> None:
    """Verify independent sessions and connection cleanup."""

    async def verify() -> None:
        database = Database(database_settings)

        try:
            pool = database.engine.pool

            assert isinstance(pool, AsyncAdaptedQueuePool)
            assert pool.size() == database_settings.db_pool_size
            assert pool.checkedout() == 0

            async with database.session() as first_session:
                async with database.session() as second_session:
                    assert first_session is not second_session

                    first_result = await first_session.execute(text("SELECT 1"))
                    second_result = await second_session.execute(text("SELECT 1"))

                    assert first_result.scalar_one() == 1
                    assert second_result.scalar_one() == 1
                    assert pool.checkedout() == 2

            assert pool.checkedout() == 0

        finally:
            await database.dispose()

    asyncio.run(
        verify(),
        loop_factory=asyncio.SelectorEventLoop,
    )


def test_database_pool_exhaustion(
    database_settings: Settings,
) -> None:
    """Verify bounded connection pooling and recovery after exhaustion."""
    settings = database_settings.model_copy(
        update={
            "db_pool_size": 1,
            "db_max_overflow": 0,
            "db_pool_timeout": 0.1,
        }
    )

    async def verify() -> None:
        database = Database(settings)

        try:
            pool = database.engine.pool

            assert isinstance(pool, AsyncAdaptedQueuePool)
            assert pool.size() == 1

            async with database.engine.connect() as connection:
                result = await connection.execute(text("SELECT 1"))

                assert result.scalar_one() == 1
                assert pool.checkedout() == 1

                with pytest.raises(SQLAlchemyTimeoutError):
                    async with database.engine.connect():
                        pytest.fail("Connection pool limit was exceeded.")

            assert pool.checkedout() == 0
            assert await database.is_ready() is True

        finally:
            await database.dispose()

    asyncio.run(
        verify(),
        loop_factory=asyncio.SelectorEventLoop,
    )


def test_database_engine_disposal(
    database_settings: Settings,
) -> None:
    """Verify disposal closes idle pooled database connections."""

    async def verify() -> None:
        database = Database(database_settings)

        try:
            original_pool = database.engine.pool

            assert isinstance(original_pool, AsyncAdaptedQueuePool)
            assert await database.is_ready() is True
            assert original_pool.checkedout() == 0
            assert original_pool.checkedin() >= 1

            await database.dispose()

            assert original_pool.checkedin() == 0
            assert database.engine.pool is not original_pool

        finally:
            await database.dispose()

    asyncio.run(
        verify(),
        loop_factory=asyncio.SelectorEventLoop,
    )
