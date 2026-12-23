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

Application features are not yet implemented.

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

## Environment Configuration

The `.env.example` file documents supported initial
application configuration variables.

When application configuration is implemented in F03,
create a local environment file:

```powershell
Copy-Item .env.example .env
```

Do not overwrite an existing `.env` file.

| Variable | Default | Description |
| --- | --- | --- |
| APP_NAME | ATLAS AI Agent Assistant | Application name |
| APP_ENV | local | Execution environment |
| APP_VERSION | 0.1.0 | Application version |
| DEBUG | false | Debug mode |
| LOG_LEVEL | INFO | Logging level |

The `.env.example` template is committed to Git.

The actual `.env` file is excluded from Git.

Environment loading and validation will be implemented
in F03 using Pydantic Settings.

## Development Tools

The following development tools were installed and
verified during SCRUM-29 (F02).

| Tool | Verified Version | Purpose |
| --- | --- | --- |
| Ruff | 0.17.8 | Linting and formatting |
| mypy | 1.20.2 | Static type checking |
| pytest | 9.2.0 | Automated testing |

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
uv run --locked mypy app
```

Ruff and mypy configurations are maintained
in `pyproject.toml`.

Application-level quality checks require application
source files, which will be introduced in F03.

## Automated Testing

ATLAS uses pytest for automated testing.

Run the test suite:

```powershell
uv run --locked pytest -q
```

Planned initial test organization:

- `tests/unit/` - Isolated component tests
- `tests/integration/` - Application integration tests

Application tests will be introduced in F03.

A successful tool installation does not mean that
application tests have passed.

## Running the Application

The FastAPI application and application startup
instructions will be introduced in F03.

Database initialization and container orchestration
will be implemented in subsequent engineering tickets.

## Repository Structure

Current repository structure:

```text
atlas-ai-agent-assistant/
├── docs/
│   └── development/
│       └── windows-setup.md
├── .env.example
├── .gitattributes
├── .gitignore
├── pyproject.toml
├── README.md
└── uv.lock
```

Local generated directories such as `.venv/` and
tool caches are excluded from version control.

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
