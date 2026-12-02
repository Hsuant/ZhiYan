# ZhiYan

ZhiYan is an independent, API-first software project. Phase 1 establishes a
small, verifiable engineering foundation without inventing an unconfirmed
business domain.

## Current Status

- Phase 1: engineering baseline.
- Business domain, primary users, workflows, persistence, frontend, and AI
  integrations are not yet confirmed.
- No reference-project business code has been copied into this repository.

## What Exists

- FastAPI application factory and clean startup entry point.
- Environment-based configuration with safe defaults and production checks.
- Structured logging and request correlation IDs.
- Stable API error envelopes with safe external messages.
- Liveness and readiness endpoints.
- Module dependency rules and a minimal plugin contract.
- Unit, integration, and architecture tests.
- Ruff, mypy, pytest, package build, and GitHub Actions checks.

## What Is Deliberately Not Included

- Business modules or database tables.
- Authentication and authorization implementation.
- Frontend application.
- Plugin discovery or dynamic code loading.
- Redis, queues, Docker deployment, or external AI services.

These require confirmed product requirements and belong to later phases.

## Quick Start

Use the project-specific Python environment provided for this workstation:

```powershell
& 'D:\Environments\Anaconda\envs\ZhiYan\python.exe' -m venv .venv --system-site-packages
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m uvicorn zhiyan.main:app --reload
```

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

## License

ZhiYan is licensed under the
[Creative Commons Attribution-NonCommercial 4.0 International License](https://creativecommons.org/licenses/by-nc/4.0/).
See [LICENSE](LICENSE) for the repository copy. Commercial use requires prior
written permission from the copyright holder.
