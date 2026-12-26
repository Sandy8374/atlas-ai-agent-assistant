# Database Session and Readiness

## Overview

ATLAS uses PostgreSQL 17, SQLAlchemy 2.x and Psycopg 3 for asynchronous database operations.

- One asynchronous engine per application lifespan.
- Independent sessions per unit of work.
- Explicit transaction management.
- Automatic engine disposal during shutdown.
- Database readiness checked using `SELECT 1`.

## Configuration

Configure database settings using `.env.example` as a reference.
Store actual credentials only in the ignored local `.env` file.

| Setting | Default |
|---|---|
| POSTGRES_HOST | 127.0.0.1 |
| POSTGRES_PORT | 5433 |
| POSTGRES_DB | atlas_db |
| DB_POOL_SIZE | 5 |
| DB_MAX_OVERFLOW | 0 |
| DB_POOL_TIMEOUT | 2 seconds |
| DB_CONNECT_TIMEOUT | 2 seconds |
| DB_READINESS_TIMEOUT | 5 seconds |

`DATABASE_URL` optionally overrides the individual PostgreSQL connection settings.

## Local Startup

Start PostgreSQL:

```powershell
docker compose up -d postgres
```

Start FastAPI on Windows:

```powershell
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000 --loop asyncio:SelectorEventLoop
```

The selector event loop ensures compatibility with Psycopg asynchronous operations on Windows.

## Health Endpoints

| Endpoint | Healthy | Database unavailable |
|---|---|---|
| GET /health/live | 200 | 200 |
| GET /health/ready | 200 | 503 |

Readiness automatically recovers when PostgreSQL becomes available.

## Testing

Standard tests:

```powershell
uv run --locked pytest -q -W error
```

Full suite with PostgreSQL integration tests:

```powershell
$env:ATLAS_RUN_DB_INTEGRATION = "1"
uv run --locked pytest -q -W error
Remove-Item Env:ATLAS_RUN_DB_INTEGRATION
```

## Failure Recovery

Use `docker compose stop postgres` and `docker compose start postgres`
to validate database outage and recovery locally.

Liveness must remain available throughout the outage.
Readiness must recover without restarting FastAPI.

Never commit credentials or delete persistent database volumes during testing.
