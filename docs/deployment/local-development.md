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

Or directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn zhiyan.main:app --reload --host 127.0.0.1 --port 8000
```

## Verify

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-RestMethod http://127.0.0.1:8000/health/ready
```

## Configuration

Copy `.env.example` to `.env` for local overrides. Never commit `.env`.

## Quality Checks

```powershell
.\scripts\check.ps1
```

## Limitations

- Docker is not required.
- No database is required.
- No frontend is present.
- No external AI provider is called.
