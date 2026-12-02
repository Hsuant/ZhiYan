# Local Development

## Prerequisites

- PowerShell 7.
- The project Python environment:
  `D:\Environments\Anaconda\envs\ZhiYan\python.exe`.
- Free space for a small project-local virtual environment.

## Bootstrap

```powershell
& 'D:\Environments\Anaconda\envs\ZhiYan\python.exe' -m venv .venv --system-site-packages
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Start

```powershell
.\scripts\dev.ps1
```

The development script runs `alembic upgrade head` before Uvicorn. The default
database is a local SQLite file for convenience; production requires
PostgreSQL.

Or directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn zhiyan.main:app --reload --host 127.0.0.1 --port 8000
```

## Verify

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-RestMethod http://127.0.0.1:8000/health/ready
```

Open `http://127.0.0.1:8000/app/`.

## Configuration

Copy `.env.example` to `.env` for local overrides. Never commit `.env`.

## Quality Checks

```powershell
.\scripts\check.ps1
```

## Limitations

- Docker is not required.
- PostgreSQL is required for production, but the local default uses SQLite.
- The P0 Web client is server-hosted and has no separate Node build.
- No external AI provider is called.
- Email delivery, object storage, backup automation, and production monitoring
  are not implemented.
