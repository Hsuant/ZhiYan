# Phase 3 Deployment Guide

## Local

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn zhiyan.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/app/`.

## AI Configuration

Defaults:

```text
ZHIYAN_AI_PROVIDER=local
ZHIYAN_AI_FALLBACK_ENABLED=true
```

External provider:

```text
ZHIYAN_AI_PROVIDER=openai_compatible
ZHIYAN_AI_BASE_URL=https://provider.example/v1
ZHIYAN_AI_MODEL=<approved-model>
ZHIYAN_AI_API_KEY=<secret-from-managed-store>
```

Do not put real keys in `.env.example`, Git, logs, or documentation.

## Production Requirements Not Provided

- PostgreSQL provisioning and migration execution.
- TLS termination.
- Secret manager integration.
- Backup/restore, retention, monitoring, and alerting.
- Load balancer and rollback procedure.

