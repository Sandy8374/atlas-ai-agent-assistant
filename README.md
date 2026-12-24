# ATLAS AI Agent Assistant

An enterprise-style Agentic AI assistant designed for
a microservices architecture, implemented incrementally
starting with a modular monolith.

## Project Overview

ATLAS is designed to help employees access organizational
knowledge, retrieve internal SOPs, resolve common IT issues,
and interact with AI-powered workflows.

The project focuses on building a secure, scalable,
maintainable, and production-oriented AI application.

## Project Objectives

- Enterprise knowledge retrieval using RAG
- Agentic AI workflow orchestration
- Microservices-based backend architecture
- Asynchronous document processing
- Secure access and tenant isolation
- AI evaluation and observability
- Automated testing and CI/CD

## Current Development Status

- Phase: 1 - Backend Foundation
- Sprint: 01 - Backend Foundation

Implemented foundation:

- Windows development workstation verification
- Git repository configuration
- Python project configuration
- Locked dependency management using uv
- Environment configuration template
- Development tooling configuration
- Validated application settings using Pydantic Settings
- Cached configuration management
- FastAPI application factory
- Application lifespan management
- Environment-controlled API documentation
- Dependency-independent liveness endpoint
- Automated unit and integration testing

The initial backend foundation is operational.

Database integration, authentication, document processing,
RAG, and Agentic AI workflows will be implemented in
subsequent engineering tickets.


## Local Development Prerequisites

The following tools have been verified on the
Windows development workstation.

| Tool | Verified Version | Status |
| --- | --- | --- |
| Git | 2.45.1.windows.1 | Passed |
| Python | 3.12.4 | Passed |
| uv | 0.14.0 | Passed |
| WSL | 3.0.5.0 | Passed |
| WSL Mode | WSL2 | Passed |
| Docker Desktop | 4.98.0 | Passed |
| Docker Engine | 29.9.2 | Passed |
| Docker Compose | 5.6.1 | Passed |
| Container OS | Linux | Passed |

These are observed workstation versions, not minimum
supported versions or security recommendations.

For detailed workstation setup, refer to the
[Windows Development Setup](docs/development/windows-setup.md).

## Repository Setup

Clone the repository:

```powershell
git clone https://github.com/Sandy8374/atlas-ai-agent-assistant.git
cd atlas-ai-agent-assistant
```

Verify Python and uv:

```powershell
py -3.12 --version
uv --version
```

Install dependencies from the committed lock file:

```powershell
uv sync --locked --python 3.12
```

Verify the project Python environment:

```powershell
uv run --locked python --version
```

uv automatically manages the local `.venv` directory.
Manual virtual environment activation is not required.

## Dependency Management

ATLAS uses uv for dependency resolution, version locking,
virtual environment management, and command execution.

- `pyproject.toml` declares project dependencies and tool settings.
- `uv.lock` records resolved dependency versions.
- `.venv/` contains the local Python environment.

Both `pyproject.toml` and `uv.lock` must be committed.

The `.venv/` directory must never be committed.

Verify lock file consistency:

```powershell
uv lock --check
```

Inspect the dependency tree:

```powershell
uv tree --locked
```

Add an application dependency when required:

```powershell
uv add <package-name>
```

Add a development dependency when required:

```powershell
uv add --dev <package-name>
```

Dependency changes must be justified by the current
engineering ticket and reviewed through a pull request.

Do not manually edit `uv.lock`.

### Application Dependencies

| Dependency | Purpose |
| --- | --- |
| FastAPI | Backend API framework |
| Pydantic Settings | Environment configuration and validation |
| Uvicorn | ASGI application server |

### Testing Dependency Compatibility

During SCRUM-30, HTTPX was replaced with HTTPX2 as a
development dependency.

The installed Starlette version deprecated HTTPX usage
with TestClient and recommended HTTPX2.

The migration was verified using package metadata,
dependency inspection, HTTP smoke tests, regression tests,
and warning-as-error execution.

HTTPX2 is used for development testing only.

Exact resolved versions are recorded in `uv.lock`.

## Environment Configuration

ATLAS uses Pydantic Settings to load and validate
application configuration.

Create a local environment file if one does not exist:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Do not overwrite an existing `.env` file.

| Variable | Default | Description |
| --- | --- | --- |
| APP_NAME | ATLAS AI Agent Assistant | Application name |
| APP_ENV | local | Execution environment |
| APP_VERSION | 0.1.0 | Application version |
| DEBUG | false | FastAPI debug mode |
| LOG_LEVEL | INFO | Configured logging level |
| API_PREFIX | /api/v1 | Reserved prefix for feature APIs |

Supported application environments:

- local
- development
- testing
- staging
- production

Supported logging levels:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

Configuration precedence for the current implementation:

1. Explicit Settings constructor arguments
2. Operating system environment variables
3. Local `.env` file
4. Application defaults

Configuration is validated during application initialization.

Invalid configuration prevents successful application
initialization.

Settings are cached using `get_settings()`.

The `.env.example` template is committed to Git.
The actual `.env` file is excluded from Git.

Database, messaging, caching, and AI provider credentials
are not required by the current application foundation.

Structured logging and feature API routing will be
implemented in subsequent engineering tickets.



## Development Tools

The following development tools have been installed
and verified during the backend foundation implementation.

| Tool | Verified Version | Purpose |
| --- | --- | --- |
| Ruff | 0.17.8 | Linting and formatting |
| mypy | 1.20.2 | Static type checking |
| pytest | 9.2.0 | Automated testing |
| HTTPX2 | 2.18.2 | FastAPI TestClient support |


Exact resolved dependency versions are maintained
in `uv.lock`.

Verify tool availability:

```powershell
uv run --locked ruff --version
uv run --locked mypy --version
uv run --locked pytest --version
```

## Code Quality

Run lint checks:

```powershell
uv run --locked ruff check .
```

Check formatting:

```powershell
uv run --locked ruff format --check .
```

Apply formatting when required:

```powershell
uv run --locked ruff format .
```

Run static type checking:

```powershell
uv run --locked mypy app tests
```

Ruff and mypy configurations are maintained
in `pyproject.toml`.



## Automated Testing

ATLAS uses pytest for automated testing and FastAPI
TestClient for application integration testing.

Test organization:

- `tests/unit/` - Isolated component tests
- `tests/integration/` - Application integration tests

Run the complete test suite:

```powershell
uv run --locked pytest
```

Run unit tests:

```powershell
uv run --locked pytest tests/unit -v
```

Run integration tests:

```powershell
uv run --locked pytest tests/integration -v
```

Run tests with warnings treated as errors:

```powershell
uv run --locked pytest -W error
```

### SCRUM-30 Verification Results

| Test category | Passed |
| --- | --- |
| Configuration unit tests | 19 |
| Application integration tests | 17 |
| Total | 36 |

The test suite verifies configuration loading, validation,
configuration precedence, caching, application creation,
HTTP responses, documentation availability, and application
imports without optional AI credentials.

Integration tests do not require a running Uvicorn server,
database, or external AI service.

These results represent the verified SCRUM-30 baseline.
They do not represent a measured source-code coverage percentage.


## Running the Application

Install dependencies from the committed lock file:

```powershell
uv sync --locked --python 3.12
```

Start the local development server:

```powershell
uv run --locked uvicorn app.main:app --reload
```

The application is available at:

http://127.0.0.1:8000

### Health Endpoint

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /health/live | Application liveness |

Verify the endpoint from another PowerShell terminal:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/health/live
```

Expected HTTP status: 200 OK.

Expected JSON response:

```json
{
    "status": "ok"
}
```

The liveness endpoint does not depend on external services.
It does not verify database or AI provider readiness.

### API Documentation

| Documentation | URL |
| --- | --- |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI schema | http://127.0.0.1:8000/openapi.json |

API documentation is enabled in local, development,
and testing environments.

API documentation is disabled in staging and production.

The root endpoint is not implemented and returns HTTP 404.

Stop the development server using Ctrl+C.

The reload option is intended for local development only.

Database initialization and container orchestration
will be implemented in subsequent engineering tickets.


## Repository Structure

Current repository structure:

```text
atlas-ai-agent-assistant/
|-- app/
|   |-- __init__.py
|   |-- core/
|   |   |-- __init__.py
|   |   `-- config.py
|   `-- main.py
|-- docs/
|   `-- development/
|       `-- windows-setup.md
|-- tests/
|   |-- unit/
|   |   `-- test_config.py
|   `-- integration/
|       `-- test_app.py
|-- .env.example
|-- .gitattributes
|-- .gitignore
|-- pyproject.toml
|-- README.md
`-- uv.lock
```

Local generated directories such as `.venv/`,
`__pycache__/`, and tool caches are excluded from
version control.

Application modules will be created incrementally
according to the engineering backlog.


## Development Workflow

1. Select an assigned Jira ticket.
2. Review requirements, dependencies, and acceptance criteria.
3. Move the Jira ticket to In Progress.
4. Create a dedicated feature branch.
5. Implement the required changes.
6. Run applicable tests and verify acceptance criteria.
7. Review changes for secrets and unintended modifications.
8. Commit and push changes.
9. Create a pull request.
10. Resolve review comments and merge into main.
11. Close the Jira ticket after meeting the Definition of Done.

Do not begin a dependent engineering ticket before
its prerequisite ticket has been accepted.

## Git Conventions

- Use a dedicated feature branch for each engineering ticket.
- Include the Jira ticket identifier in commit messages.
- Do not commit directly to main.
- Review staged changes before committing.
- Merge only after successful review and applicable tests.
- Maintain consistent line endings using `.gitattributes`.

Example commit message:

```text
chore(SCRUM-29): initialize repository and dependencies
```

## Security Guidelines

- Never commit credentials or API keys.
- Never commit actual environment secrets.
- Never commit private keys or access tokens.
- Never commit local virtual environments.
- Use synthetic data for development and testing.
- Do not upload confidential enterprise documents.
- Verify staged changes before committing and pushing.
- Do not provision paid infrastructure without approval.
- Treat `.gitignore` as a safeguard, not a security boundary.

## Documentation

- [Windows Development Setup](docs/development/windows-setup.md)

Additional architecture, API, testing, and deployment
documentation will be maintained as implementation progresses.

## Project Management

Development is organized using Agile Scrum,
with Jira epics, engineering tasks, subtasks,
sprint planning, dependencies, and acceptance criteria.

Each engineering ticket must satisfy its
Definition of Done before closure.

## Disclaimer

ATLAS is an independent portfolio project designed
to demonstrate enterprise software engineering
and Agentic AI development practices.
