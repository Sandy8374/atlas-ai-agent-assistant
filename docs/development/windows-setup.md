
# Windows Development Setup

## 1. Purpose

This document describes the workstation prerequisites,
verification procedures, and local infrastructure setup
for ATLAS development.

The objective is to establish a reproducible, secure,
and cost-controlled development environment for
backend services.

## 2. Verification Information

### Workstation Verification

- Phase: 1 - Backend Foundation
- Sprint: 01
- Engineering ticket: SCRUM-28 (F01)
- Subtask: SCRUM-91 (F01.6)
- Verification date: 2026-12-23
- Operating system: Windows
- Architecture: AMD64 (64-bit)

### PostgreSQL Infrastructure Verification

- Phase: 1 - Backend Foundation
- Sprint: 01
- Engineering ticket: SCRUM-31 (F04)
- Verification date: 2026-12-26
- PostgreSQL version: 17.12
- Deployment environment: Local Docker Desktop
- Container architecture: linux/amd64
- Infrastructure cost: No additional cloud cost

## 3. Verified Tool Versions

| Component | Observed Version | Result |
| --- | --- | --- |
| Git | 2.45.1.windows.1 | PASS |
| Python | 3.12.4 | PASS |
| OpenSSL | 3.0.13 | PASS |
| uv | 0.14.0 | PASS |
| WSL | 3.0.5.0 | PASS |
| WSL Mode | WSL2 | PASS |
| Linux Kernel | 6.18.58.1-1 | PASS |
| Docker Desktop | 4.98.0 | PASS |
| Docker Client | 29.9.2 | PASS |
| Docker Engine | 29.9.2 | PASS |
| Docker Compose | v5.6.1 | PASS |
| Docker OS | Linux | PASS |
| PostgreSQL | 17.12 | PASS |

These versions represent the verified development
environment baseline.

They are not minimum supported versions.

The PostgreSQL image uses the PostgreSQL 17 Alpine
release series. The exact patch version may change
when the image is updated.

## 4. Git Verification

Run the following commands in PowerShell:

```powershell
git --version
where.exe git
```

Expected result:

- Git is installed and accessible.
- Git executable location is returned.

Verification status: PASS.

## 5. Python Verification

ATLAS uses Python 3.12.

```powershell
py -3.12 --version
```

Verify the Python runtime:

```powershell
py -3.12 -c "import sys, platform, ssl; print(sys.version); print(platform.machine()); print(ssl.OPENSSL_VERSION)"
```

Expected result:

- Python 3.12 is available.
- Architecture is AMD64.
- SSL module loads successfully.

Verification status: PASS.

Python 3.7 is also installed on the verified workstation
but must not be used for ATLAS development.

## 6. uv Verification

uv is used for Python dependency and environment management.

```powershell
uv --version
where.exe uv
uv python list --only-installed
```

Expected result:

- uv is installed and accessible.
- Python 3.12 is detected.

Verification status: PASS.

## 7. WSL2 Verification

```powershell
wsl --version
wsl --status
wsl -l -v
```

Expected result:

- WSL is installed.
- Default WSL version is 2.
- Ubuntu and docker-desktop distributions use WSL2.

Verification status: PASS.

WSL1 is not required for ATLAS development.

## 8. Docker Verification

Start Docker Desktop before executing these commands.

```powershell
docker --version
docker version
docker info --format '{{.OSType}}'
```

Expected result:

- Docker client is accessible.
- Docker server is accessible.
- Container operating system is Linux.

Verification status: PASS.

## 9. Docker Compose Verification

```powershell
docker compose version
docker compose --help
```

Expected result:

- Docker Compose is installed.
- Compose commands are accessible.

Verification status: PASS.

## 10. Repository Setup

Repository:

https://github.com/Sandy8374/atlas-ai-agent-assistant

Selected local development directory:

```text
C:\Projects\atlas-ai-agent-assistant
```

Clone the repository into a dedicated location.

```powershell
git clone https://github.com/Sandy8374/atlas-ai-agent-assistant.git
cd atlas-ai-agent-assistant
```

Verify the repository:

```powershell
git status
git remote -v
git branch
```

Install the project dependencies:

```powershell
uv sync --locked
```

Verify the dependency lock file:

```powershell
uv lock --check
```

## 11. Local PostgreSQL Infrastructure

### 11.1 Purpose

PostgreSQL is the authoritative relational database
for ATLAS application data.

The database will support future application features
including:

- Tenant management.
- User management.
- Document metadata.
- Conversation metadata.
- Agent execution records.
- Human approval records.
- Application audit records.

SCRUM-31 establishes the local database infrastructure.

Application database connectivity, schema migrations,
and business data models are implemented in subsequent
engineering tickets.

### 11.2 Infrastructure Configuration

PostgreSQL is managed through Docker Compose.

| Configuration | Value |
| --- | --- |
| Compose service | postgres |
| Docker image | postgres:17-alpine |
| Container platform | linux/amd64 |
| Database name | atlas_db |
| Database user | atlas_user |
| Host address | 127.0.0.1 |
| Host port | 5433 |
| Container port | 5432 |
| Named volume | postgres_data |
| Container data directory | /var/lib/postgresql/data |
| Restart policy | unless-stopped |
| Health check | pg_isready |

The host port is intentionally configured as 5433
because port 5432 is already occupied on the verified
Windows workstation.

The container continues to use PostgreSQL's default
internal port of 5432.

### 11.3 Environment Configuration

The repository contains an environment configuration
template named `.env.example`.

Create a local `.env` file if one does not already exist.

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Open the local configuration file:

```powershell
notepad .env
```

Configure the following PostgreSQL variables while
preserving existing application configuration:

```dotenv
POSTGRES_DB=atlas_db
POSTGRES_USER=atlas_user
POSTGRES_PASSWORD=
```

Set a strong, unique local development password for
`POSTGRES_PASSWORD` before starting PostgreSQL.

The password must not remain empty.

The actual password must never be committed to Git.

Verify that the local environment file is ignored:

```powershell
git check-ignore -v .env
git ls-files -- .env
```

Expected result:

- The `.env` file matches a Git ignore rule.
- The second command produces no output.
- The `.env.example` template remains tracked.

Do not overwrite an existing `.env` file containing
valid application configuration.

### 11.4 Docker Image Verification

Verify whether the required image is available locally:

```powershell
docker image inspect postgres:17-alpine --format '{{.Os}}/{{.Architecture}}'
```

Expected result on the verified workstation:

```text
linux/amd64
```

If the image is not available, download it:

```powershell
docker pull postgres:17-alpine
```

The image is available without provisioning paid
cloud infrastructure.

### 11.5 Host Port Availability

Before starting PostgreSQL for the first time,
verify that host port 5433 is available.

```powershell
Get-NetTCPConnection -LocalPort 5433 -State Listen -ErrorAction SilentlyContinue
```

Expected result before initial startup:

- No listening process is returned.

If another process is using the port, identify the
process before taking corrective action.

Do not stop unrelated applications or database services
without reviewing their purpose.

### 11.6 Docker Compose Configuration Validation

Validate the Compose configuration:

```powershell
docker compose config --quiet
```

Check the exit code:

```powershell
$LASTEXITCODE
```

Expected result:

```text
0
```

Docker Compose must reject the configuration when
the required PostgreSQL password is missing or empty.

Use quiet validation to avoid printing resolved
environment secrets into the terminal.

### 11.7 Start PostgreSQL

Start the local database service:

```powershell
docker compose up -d --pull never postgres
```

The command creates the required container, network,
and persistent named volume when they do not exist.

Verify the service status:

```powershell
docker compose ps
```

Expected result:

- PostgreSQL container is running.
- Container health eventually becomes healthy.
- Host port 5433 is mapped to container port 5432.

Expected port mapping:

```text
127.0.0.1:5433->5432/tcp
```

The initial health status may be `starting` while
PostgreSQL initializes.

Wait until the container becomes healthy before
performing database operations.

### 11.8 Health Verification

Verify the container health:

```powershell
docker inspect atlas-ai-agent-assistant-postgres-1 --format '{{.State.Health.Status}}'
```

Expected result:

```text
healthy
```

Verify PostgreSQL readiness:

```powershell
docker compose exec postgres pg_isready -h 127.0.0.1 -p 5432 -U atlas_user -d atlas_db
```

Expected result:

```text
127.0.0.1:5432 - accepting connections
```

The `pg_isready` command verifies whether PostgreSQL
is accepting connections.

It does not verify successful password authentication
or application-level database operations.

### 11.9 Network Verification

Verify the published port:

```powershell
docker compose port postgres 5432
```

Expected result:

```text
127.0.0.1:5433
```

Verify Windows host connectivity:

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 5433
```

Expected result:

```text
TcpTestSucceeded : True
```

Verify the Compose network:

```powershell
docker network ls --filter name=atlas-ai-agent-assistant
```

Expected network name for the default project:

```text
atlas-ai-agent-assistant_default
```

The network uses the Docker bridge driver.

### 11.10 Database Connection Endpoints

The connection endpoint depends on where the client
application is running.

| Client Location | Database Host | Port |
| --- | --- | --- |
| Windows host | 127.0.0.1 | 5433 |
| Same Compose network | postgres | 5432 |
| PostgreSQL container | 127.0.0.1 | 5432 |

Applications running on Windows must use the published
host port.

Applications running inside the same Docker Compose
network must use the PostgreSQL service name and
internal container port.

### 11.11 Connect Using PostgreSQL Client

The PostgreSQL Docker image includes the `psql`
command-line client.

Connect using the existing PostgreSQL container:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db
```

Verify the database identity:

```sql
SELECT current_database(), current_user;
```

Expected result:

```text
current_database | current_user
-----------------+-------------
atlas_db         | atlas_user
```

Verify the PostgreSQL version:

```sql
SELECT version();
```

Verify basic SQL execution:

```sql
SELECT 1 AS health_check;
```

Useful PostgreSQL client commands:

| Command | Purpose |
| --- | --- |
| `\l` | List databases |
| `\dt` | List tables |
| `\du` | List database roles |
| `\dn` | List schemas |
| `\conninfo` | Display connection information |
| `\?` | Display client command help |
| `\q` | Exit PostgreSQL client |

PostgreSQL client commands beginning with a backslash
are not standard SQL statements.

Exit the client:

```text
\q
```

A SQL command can also be executed directly from
PowerShell without opening an interactive session.

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db -c "SELECT 1 AS health_check;"
```

### 11.12 Password Authentication Verification

A PostgreSQL client installed directly on Windows
is not required for local infrastructure testing.

A temporary Docker container can reuse the existing
PostgreSQL image to verify authentication through
the published database port.

Execute:

```powershell
docker run --rm -it --pull never postgres:17-alpine psql -h host.docker.internal -p 5433 -U atlas_user -d atlas_db -W
```

For negative authentication testing, enter an
intentionally incorrect password.

Expected result:

```text
FATAL: password authentication failed for user "atlas_user"
```

Check the exit code:

```powershell
$LASTEXITCODE
```

Expected result:

```text
2
```

Repeat the connection command and enter the correct
local development password.

Expected result:

- Authentication succeeds.
- The PostgreSQL interactive terminal opens.
- Database identity is atlas_db.
- Database user is atlas_user.

The `--rm` option automatically removes the temporary
client container when the command exits.

This verification succeeded on the tested Docker
Desktop workstation.

The availability of `host.docker.internal` and its
access to localhost-published ports can depend on
the Docker Desktop networking configuration.

### 11.13 Local Authentication Limitations

The PostgreSQL image can permit trusted authentication
for local connections inside the database container.

Consequently, an internal loopback or Unix socket
connection may succeed without validating a password.

The `-W` option forces the PostgreSQL client to prompt
for a password. It does not force the server to use
password-based authentication.

Password enforcement depends on the server's
`pg_hba.conf` authentication rules.

The following behavior was observed during F04 testing:

- Internal loopback connection accepted an incorrect
  password.
- External connection through the published port
  rejected an incorrect password.
- External connection through the published port
  accepted the correct password.

The exact matching authentication rules were not
independently inspected.

No custom authentication configuration was introduced
during F04.

This configuration is intended for local development
only and must not be treated as a production security
baseline.

The initial database user created through `POSTGRES_USER`
has superuser privileges.

Production deployments must use appropriately restricted
database roles and hardened authentication policies.

### 11.14 Persistent Database Storage

PostgreSQL data is stored in a Docker named volume.

The Compose volume name is:

```text
postgres_data
```

With the default project name, Docker creates:

```text
atlas-ai-agent-assistant_postgres_data
```

Verify the volume:

```powershell
docker volume ls --filter name=atlas-ai-agent-assistant
```

Verify the container volume mount:

```powershell
docker inspect atlas-ai-agent-assistant-postgres-1 --format '{{json .Mounts}}'
```

Expected mount destination:

```text
/var/lib/postgresql/data
```

The named volume stores PostgreSQL database files
independently of the container lifecycle.

Database records must survive:

- Container stop and start.
- Container restart.
- Container recreation using the same volume.

Persistent volumes are not a substitute for database
backups or disaster recovery procedures.

### 11.15 PostgreSQL Lifecycle Management

Stop PostgreSQL without removing the container:

```powershell
docker compose stop postgres
```

Start the existing container:

```powershell
docker compose start postgres
```

Restart PostgreSQL:

```powershell
docker compose restart postgres
```

Recreate PostgreSQL while preserving the named volume:

```powershell
docker compose up -d --force-recreate --pull never postgres
```

Inspect running services:

```powershell
docker compose ps
```

Inspect running and stopped services:

```powershell
docker compose ps -a
```

Inspect recent PostgreSQL logs:

```powershell
docker compose logs --tail 60 postgres
```

Follow PostgreSQL logs:

```powershell
docker compose logs -f postgres
```

Use Ctrl+C to exit log streaming.

Exiting log streaming does not stop PostgreSQL.

### 11.16 Database Failure and Recovery Testing

Stop the database service:

```powershell
docker compose stop postgres
```

Verify the stopped container:

```powershell
docker compose ps -a
```

Expected status:

```text
Exited (0)
```

Verify database unavailability:

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 5433
```

Expected result:

```text
TcpTestSucceeded : False
```

Start the database again:

```powershell
docker compose start postgres
```

Wait until the database becomes healthy.

```powershell
docker compose ps
```

Verify database recovery:

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 5433
```

Expected result:

```text
TcpTestSucceeded : True
```

An intentional container stop is not an unexpected
process crash.

The restart policy does not immediately restart a
container that has been manually stopped.

### 11.17 Database Persistence Testing

Connect to the PostgreSQL database:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db
```

Create a temporary test table:

```sql
CREATE TABLE f04_persistence_test (
    id INTEGER PRIMARY KEY,
    message TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

Insert a synthetic test record:

```sql
INSERT INTO f04_persistence_test (id, message)
VALUES (1, 'ATLAS SCRUM-31 persistence verification');
```

Verify the record:

```sql
SELECT * FROM f04_persistence_test;
```

Record the generated timestamp for comparison.

Exit the PostgreSQL client:

```text
\q
```

Restart the database:

```powershell
docker compose restart postgres
```

Wait until PostgreSQL becomes healthy.

Verify that the original record remains available:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db -c "SELECT * FROM f04_persistence_test;"
```

Capture the existing container ID:

```powershell
docker compose ps -q postgres
```

Recreate the PostgreSQL container:

```powershell
docker compose up -d --force-recreate --pull never postgres
```

Verify the new container ID:

```powershell
docker compose ps -q postgres
```

The container ID must differ from the original ID.

Wait until the replacement container becomes healthy.

```powershell
docker compose ps
```

Verify the original database record:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db -c "SELECT * FROM f04_persistence_test;"
```

Expected result:

- Original record ID remains unchanged.
- Original message remains unchanged.
- Original creation timestamp remains unchanged.
- Persistent named volume remains available.

Verify the named volume:

```powershell
docker volume ls --filter name=atlas-ai-agent-assistant
```

Remove the temporary test table after verification:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db -c "DROP TABLE IF EXISTS f04_persistence_test;"
```

Verify the table removal:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db -c "SELECT to_regclass('public.f04_persistence_test');"
```

Expected result:

- The query returns SQL NULL.
- The temporary table no longer exists.

This procedure must only be performed against the
local development database using synthetic test data.

### 11.18 Database Initialization Behavior

The PostgreSQL Docker image initializes the database
when its data directory is empty.

The following environment variables are used during
initial database creation:

- POSTGRES_DB
- POSTGRES_USER
- POSTGRES_PASSWORD

Changing these environment variables after database
initialization does not automatically update existing
database users, passwords, or database names.

Existing database credentials must be changed using
appropriate PostgreSQL administration procedures.

Do not delete the persistent volume simply to apply
a password change.

## 12. Troubleshooting

### Command Not Recognized

Check whether the required tool is installed and
available through the system PATH.

Restart the terminal after changing PATH settings.

### Python Version Mismatch

Use the Python launcher to explicitly select Python 3.12.

### Docker Server Unavailable

Start Docker Desktop and wait for the engine to initialize.

Verify the Docker server:

```powershell
docker info
```

### Incorrect Docker Container Mode

Ensure Docker Desktop is configured to use Linux containers.

### WSL1 Warning

WSL1 is not required when WSL2 is correctly configured.

### PostgreSQL Image Not Available

Download the required image:

```powershell
docker pull postgres:17-alpine
```

Verify the image before starting the database.

### PostgreSQL Password Not Configured

If Docker Compose reports that `POSTGRES_PASSWORD`
must be set, verify that the local `.env` file exists
and contains a non-empty password.

```powershell
Test-Path .env
docker compose config --quiet
```

Do not print the password into terminal output,
documentation, or support messages.

### PostgreSQL Port Already Allocated

Inspect the host port:

```powershell
Get-NetTCPConnection -LocalPort 5433 -State Listen -ErrorAction SilentlyContinue
```

Inspect existing Docker containers:

```powershell
docker ps -a
```

Identify the conflicting service before modifying
the ATLAS port configuration.

Do not terminate unrelated database processes.

### PostgreSQL Container Unhealthy

Inspect container status:

```powershell
docker compose ps -a
```

Inspect database logs:

```powershell
docker compose logs --tail 100 postgres
```

Verify PostgreSQL readiness:

```powershell
docker compose exec postgres pg_isready -h 127.0.0.1 -p 5432 -U atlas_user -d atlas_db
```

Review the underlying error before restarting or
recreating the container.

### PostgreSQL Client Not Installed on Windows

The `psql` command may not be available in the
Windows system PATH.

Check availability:

```powershell
Get-Command psql -ErrorAction SilentlyContinue
```

Use the PostgreSQL client included in the existing
database container:

```powershell
docker compose exec postgres psql -U atlas_user -d atlas_db
```

For external password verification, use the temporary
client container described in Section 11.12.

A separate Windows PostgreSQL installation is not
required for this development setup.

### PostgreSQL Authentication Failed

Verify the following:

- Correct database name.
- Correct database username.
- Correct local password.
- Correct connection host and port.
- Whether the database was initialized using an
  earlier password.

Remember that changing `.env` does not automatically
change the password of an existing PostgreSQL role.

If internal and external authentication behavior
differs, review the PostgreSQL authentication rules
before modifying the server configuration.

### External Client Cannot Reach PostgreSQL

Verify the Windows host port:

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 5433
```

Verify the published Docker port:

```powershell
docker compose port postgres 5432
```

If a temporary client container cannot reach
`host.docker.internal`, review Docker Desktop
networking or use a Windows PostgreSQL client.

Do not expose PostgreSQL on all host interfaces
simply to resolve a local connectivity issue.

### PostgreSQL Locale Warning

The Alpine-based PostgreSQL image may report warnings
related to unavailable system locales during
initialization.

Review the complete initialization logs and verify
database readiness and SQL execution.

Locale warnings were observed during F04 testing
but did not prevent successful database initialization.

Locale and collation requirements must be evaluated
separately for production deployments.

### Database Data Missing After Recreation

Verify that the original named volume still exists:

```powershell
docker volume ls
```

Inspect the PostgreSQL container mount:

```powershell
docker inspect atlas-ai-agent-assistant-postgres-1 --format '{{json .Mounts}}'
```

Confirm that the correct volume is mounted at:

```text
/var/lib/postgresql/data
```

Check whether the Compose project name or volume
configuration has changed.

Do not delete or recreate volumes until the cause
of the missing data has been identified.

## 13. Security and Cost Controls

### 13.1 Secret Management

- Never commit API keys, passwords, or access tokens.
- Never commit actual environment secrets.
- Keep local database credentials in `.env`.
- Keep `.env` excluded from Git tracking.
- Commit only environment configuration templates.
- Do not print resolved secrets in terminal output.
- Do not include passwords in Git commit messages.
- Do not include credentials in Jira comments.
- Avoid sharing unredacted configuration or logs.

Local `.env` files and container environment variables
are development configuration mechanisms.

They are not equivalent to production secret managers.

### 13.2 Network Security

- Bind PostgreSQL to the Windows localhost interface.
- Do not publish PostgreSQL on all host interfaces.
- Use the internal Compose network for container
  communication.
- Do not attach unrelated containers to the ATLAS
  network without a valid development requirement.
- Do not expose the local database to the internet.

Localhost binding restricts the published host port.

It does not prevent access by authorized local
processes or containers with appropriate network access.

### 13.3 Database Security

- Use a strong, unique local database password.
- Use synthetic data for development and testing.
- Do not include confidential enterprise documents.
- Do not use production database credentials locally.
- Treat the initial PostgreSQL superuser as a
  local-development-only account.
- Do not treat local authentication defaults as
  production security controls.

### 13.4 Persistent Volume Protection

The following command removes Compose-managed named
volumes in addition to containers and networks:

```powershell
docker compose down -v
```

WARNING: Do not execute this command during normal
ATLAS development.

Removing the PostgreSQL volume destroys the database
files stored in that volume.

Volume removal requires explicit approval and an
appropriate backup or recovery plan.

Do not use Docker volume pruning as a routine
troubleshooting procedure.

### 13.5 Cost Controls

- Use local Docker infrastructure during backend
  foundation development.
- Do not provision paid cloud infrastructure during
  F01 or F04.
- Reuse existing Docker images when available.
- Stop unused development services when appropriate.
- Do not provision managed PostgreSQL services
  without an approved infrastructure requirement.

## 14. Regression Testing

Run the following checks from the repository root
after making infrastructure or application changes.

### Dependency Lock Verification

```powershell
uv lock --check
```

### Code Linting

```powershell
uv run ruff check .
```

### Code Formatting

```powershell
uv run ruff format --check .
```

### Static Type Checking

```powershell
uv run mypy .
```

### Automated Tests

```powershell
uv run pytest -v -W error
```

### Git Whitespace Validation

```powershell
git diff --check
```

All applicable checks must pass before submitting
a pull request.

## 15. Verification Summary

### 15.1 Workstation Verification - SCRUM-28

All workstation availability checks passed.

The workstation is ready for backend development.

### 15.2 PostgreSQL Verification - SCRUM-31

| Verification | Observed Result | Status |
| --- | --- | --- |
| Docker Compose validation | Exit code 0 | PASS |
| Missing password validation | Configuration rejected | PASS |
| PostgreSQL startup | Container started | PASS |
| PostgreSQL health | Healthy | PASS |
| Database identity | atlas_db | PASS |
| Database user | atlas_user | PASS |
| SQL execution | Successful | PASS |
| Host port binding | 127.0.0.1:5433 | PASS |
| Persistent volume mount | Verified | PASS |
| Correct external password | Connection accepted | PASS |
| Incorrect external password | Connection rejected | PASS |
| Authentication failure exit code | 2 | PASS |
| Container stop | Exited (0) | PASS |
| Connectivity after stop | TCP False | PASS |
| Container start | Started successfully | PASS |
| Connectivity after start | TCP True | PASS |
| Stop and start persistence | Record preserved | PASS |
| Container restart | Restart successful | PASS |
| Container recreation | Container ID changed | PASS |
| Health after recreation | Healthy | PASS |
| Data after recreation | Original record preserved | PASS |
| Named volume retention | Volume retained | PASS |
| Temporary test table cleanup | Table removed | PASS |
| Final database health | Healthy | PASS |

The persistence test preserved the original record
and its creation timestamp across container lifecycle
operations.

A separate SQL query was not executed immediately
after the explicit restart operation.

The subsequent container recreation test confirmed
that the original record survived both restart
and recreation.

### 15.3 Regression Test Results

Verification date: 2026-12-26.

| Check | Observed Result | Status |
| --- | --- | --- |
| Dependency lock | 32 packages resolved | PASS |
| Ruff linting | All checks passed | PASS |
| Ruff formatting | 8 files formatted | PASS |
| Mypy | No issues in 6 source files | PASS |
| Integration tests | 17 passed | PASS |
| Unit tests | 19 passed | PASS |
| Total automated tests | 36 passed | PASS |
| Test execution time | 2.47 seconds | PASS |
| Git whitespace validation | No errors | PASS |

The existing automated tests validate application
configuration and application factory functionality.

PostgreSQL infrastructure verification was performed
through manual runtime tests.

Automated application-to-database integration testing
is outside the scope of F04.

### 15.4 Remaining Implementation Scope

The following activities remain outside the scope
of SCRUM-31:

- SQLAlchemy database engine configuration.
- Application database session management.
- Application database readiness endpoint.
- Database schema migrations.
- Business entity models.
- Application CRUD operations.
- Application authentication and authorization.
- Production database role management.
- Production authentication hardening.
- Automated database integration testing.
- Database backup and disaster recovery.
- Security patch assessment.
- Cloud infrastructure provisioning.

These activities will be addressed during subsequent
implementation tickets.

The local PostgreSQL infrastructure is ready for
the next backend foundation implementation stage.
