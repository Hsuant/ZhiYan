# ZhiYan

ZhiYan is an independent personalized learning planning platform. It turns a
learning goal into a structured, trackable, and verifiable path.

## Current Status

- Phase 3: product workspace, controlled AI adapters, knowledge graph,
  explainable recommendations, measured-time analytics, learning resources,
  transactional domain events, and static extension contracts are implemented.
- Phase 2 P0 remains available: identity, learning plans, rule-based path
  generation, task progress, assessments, versioned adjustments, REST API, and
  responsive Web workspace.
- Production database target: PostgreSQL with Alembic migrations.
- The P0 acceptance loop is covered by file-database integration tests.
- External AI is optional and disabled by default; deterministic local AI and
  the rule planner are the operational fallback.

## What Exists

- FastAPI application factory and clean startup entry point.
- Email registration, login, opaque server-side sessions, and owner isolation.
- Learning goal, structured path, task, progress, assessment, and adjustment
  persistence.
- Responsive Web workspace served at `/app/`.
- Alembic migration from an empty database.
- Environment-based configuration with safe defaults and production checks.
- Structured logging and request correlation IDs.
- Stable API error envelopes with safe external messages.
- Liveness and readiness endpoints.
- Unit, integration, migration, authorization, AI evaluation, and browser
  acceptance tests.
- Ruff, mypy, pytest, package build, and GitHub Actions checks.

## What Is Deliberately Not Included

- Plugin discovery or dynamic code loading.
- Redis, queues, Docker deployment, or external AI services by default.
- Dynamic third-party plugin loading or marketplace behavior.
- Email verification delivery or object storage.

## Quick Start

Use the project-specific Python environment provided for this workstation:

```powershell
& 'D:\Environments\Anaconda\envs\ZhiYan\python.exe' -m venv .venv --system-site-packages
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn zhiyan.main:app --reload
```

Open `http://127.0.0.1:8000/app/` for the Web workspace.

Health checks:

```text
GET http://127.0.0.1:8000/health/live
GET http://127.0.0.1:8000/health/ready
```

Run all quality checks:

```powershell
.\scripts\check.ps1
```

## Documentation

- [Environment audit](docs/project-initialization/environment-audit.md)
- [Reference analysis](docs/reference-analysis/pathmind-analysis.md)
- [Product vision](docs/product/product-vision.md)
- [Requirements baseline](docs/product/requirements.md)
- [Architecture overview](docs/architecture/architecture-overview.md)
- [Technology stack](docs/architecture/technology-stack.md)
- [Security baseline](docs/security/security-baseline.md)
- [Direct dependency licenses](docs/security/dependency-licenses.md)
- [Implementation roadmap](docs/roadmap/implementation-roadmap.md)
- [Phase 2 business scope](docs/domain/business-scope.md)
- [Core API reference](docs/api/core-api-reference.md)
- [UI guideline](docs/design/ui-guideline.md)
- [Phase 2 testing report](docs/development/phase-2-testing-report.md)
- [Phase 2 completion report](docs/project-initialization/phase-2-completion-report.md)
- [Phase 3 audit report](docs/phase-3/audit-report.md)
- [Phase 3 completion report](docs/phase-3/phase-3-completion-report.md)

## License

ZhiYan is licensed under the
[Creative Commons Attribution-NonCommercial 4.0 International License](https://creativecommons.org/licenses/by-nc/4.0/).
See [LICENSE](LICENSE) for the repository copy. Commercial use requires prior
written permission from the copyright holder.
