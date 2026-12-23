# Windows Development Setup

## 1. Purpose

This document describes the workstation prerequisites
and verification procedure for ATLAS local development.

The objective is to establish a reproducible development
environment before implementing backend services.

## 2. Verification Information

- Phase: 1 - Backend Foundation
- Sprint: 01
- Engineering ticket: SCRUM-28 (F01)
- Subtask: SCRUM-91 (F01.6)
- Verification date: 2026-12-23
- Operating system: Windows
- Architecture: AMD64 (64-bit)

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

These versions represent the verified workstation baseline.
They are not minimum supported versions.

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

## 11. Troubleshooting

### Command Not Recognized

Check whether the required tool is installed and
available through the system PATH.

Restart the terminal after changing PATH settings.

### Python Version Mismatch

Use the Python launcher to explicitly select Python 3.12.

### Docker Server Unavailable

Start Docker Desktop and wait for the engine to initialize.

### Incorrect Docker Container Mode

Ensure Docker Desktop is configured to use Linux containers.

### WSL1 Warning

WSL1 is not required when WSL2 is correctly configured.

## 12. Security and Cost Controls

- Never commit API keys, passwords, or access tokens.
- Never commit actual environment secrets.
- Use synthetic data for development and testing.
- Do not include confidential enterprise documents.
- Do not provision paid infrastructure during F01.

## 13. Verification Summary

All workstation availability checks have passed.

The workstation is ready for initial backend development.

The following activities remain outside the scope of F01:

- Application dependency compatibility testing.
- Security patch assessment.
- Application container orchestration testing.
- Database initialization.
- Cloud infrastructure provisioning.

These activities will be addressed during subsequent
implementation tickets.