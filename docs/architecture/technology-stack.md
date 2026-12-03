# ZhiYan Technology Stack

Status: Phase 2 P0 selected stack.

## Selection Rules

- Prefer the smallest stack that satisfies confirmed requirements.
- Prefer stable, typed, well-documented tools with low operational overhead.
- A package being installed on the workstation is not a reason to select it.
- PostgreSQL, SQLAlchemy, and Alembic are selected for the confirmed persistent
  learning domain.
- Cache, queue, container runtime, and provider SDKs remain unselected without
  a confirmed use case.

## Runtime and Language

### Python 3.11

- **Purpose:** primary implementation language.
- **Reason:** required project environment is Python 3.11, FastAPI and
  Pydantic support it, and the team environment is already prepared.
- **Advantages:** broad library ecosystem, clear typing support, low startup
  overhead for this application class.
- **Limitations:** the supplied patch version is 3.11.0 and should be upgraded
  to the latest supported 3.11 patch before production work.
- **Alternatives:** Python 3.12, Node.js, Go.
- **Migration cost:** medium if business modules become deeply Python-specific.
- **Maintenance cost:** moderate and well understood.
- **Compatibility:** compatible with the selected FastAPI and test tooling.

## Backend

### SQLAlchemy, Alembic, and PostgreSQL

- SQLAlchemy 2.x maps persistence rows separately from domain entities.
- Alembic is the versioned migration tool.
- PostgreSQL is the production database.
- SQLite file databases are test/local-smoke substitutes only.

### FastAPI

- **Purpose:** HTTP API application framework.
- **Reason:** typed request handling, OpenAPI generation, dependency injection,
  and a small application surface.
- **Advantages:** strong Pydantic integration, testability, explicit API
  contracts.
- **Limitations:** async behavior still requires disciplined design; the
  framework does not provide domain architecture.
- **Alternatives:** Litestar, Flask, Django REST Framework.
- **Migration cost:** medium at the HTTP boundary, high if routes contain
  business logic.
- **Maintenance cost:** moderate.
- **Compatibility:** tested in the supplied environment at 0.165.0.
- **Declared range:** `>=0.115,<1.0`.

### Uvicorn

- **Purpose:** ASGI development and deployment server.
- **Reason:** standard FastAPI runtime with a minimal local setup.
- **Advantages:** simple operation and clear process model.
- **Limitations:** orchestration, TLS termination, and production process
  management are deployment concerns outside this phase.
- **Alternatives:** Hypercorn, Granian.
- **Migration cost:** low at the ASGI boundary.
- **Maintenance cost:** low.
- **Compatibility:** tested at 0.55.0.
- **Declared range:** `>=0.30,<1.0`.

### Pydantic v2 and Pydantic Settings

- **Purpose:** typed data validation and configuration.
- **Reason:** native fit with FastAPI and explicit environment configuration.
- **Advantages:** validation at boundaries, typed settings, clear error
  handling.
- **Limitations:** domain models should not be reduced to transport schemas;
  settings can become a hidden service locator if overused.
- **Alternatives:** attrs with cattrs, dataclasses plus custom validation.
- **Migration cost:** medium for persisted or externally published schemas.
- **Maintenance cost:** moderate.
- **Compatibility:** Pydantic 2.14.4 and Pydantic Settings 2.16.3 were verified
  in the supplied environment.
- **Declared ranges:** `pydantic>=2.9,<3.0`,
  `pydantic-settings>=2.5,<3.0`.

## Quality Tooling

### pytest

- **Purpose:** unit, integration, and architecture tests.
- **Reason:** standard Python test runner with clear fixtures and broad
  ecosystem support.
- **Limitations:** no built-in mutation testing or static analysis.
- **Alternatives:** unittest.
- **Migration cost:** low.
- **Maintenance cost:** low.

### Ruff

- **Purpose:** formatting and linting.
- **Reason:** one fast tool for both formatting and static style checks.
- **Limitations:** type checking is delegated to mypy.
- **Alternatives:** Black plus Flake8 plus isort.
- **Migration cost:** low.
- **Maintenance cost:** low.

### mypy

- **Purpose:** static type checking.
- **Reason:** catches contract mistakes in the Python codebase and supports a
  typed public boundary.
- **Limitations:** third-party stubs vary; strictness should grow with the
  codebase.
- **Alternatives:** pyright.
- **Migration cost:** low now, higher after large untyped modules appear.
- **Maintenance cost:** moderate.

### GitHub Actions

- **Purpose:** repeatable install, quality, test, and build checks.
- **Reason:** repository hosting is not yet finalized, but the instruction
  requires a baseline automation workflow.
- **Limitations:** the workflow assumes GitHub; it can be translated later.
- **Migration cost:** low due to shell-based commands.
- **Maintenance cost:** low.

## Deliberately Deferred Technologies

| Technology | Reason deferred | Trigger for reconsideration |
| --- | --- | --- |
| Redis | No measured cache, queue, or shared-state requirement. | Verified latency, coordination, or background-job need. |
| React / TypeScript / Vite | The approved P0 Web workspace does not need a separate build pipeline. | Measured frontend complexity or team workflow need. |
| Next.js | Server-side rendering and a separate Node runtime are not required. | SEO or deployment requirement after P0. |
| Gradio | No rapid internal demo requirement. | A time-boxed prototype need with explicit disposal plan. |
| AI provider SDKs | Rule generation satisfies P0; provider privacy and budget remain open. | Approved provider, data policy, and evaluation plan. |
| Docker | Local Python and CI are sufficient. | Reproducible deployment target or multi-service runtime. |
| Kubernetes / queues / service mesh | No scale or operational evidence. | Measured operational constraint and accepted ADR. |

## Version Policy

- Python compatibility is declared in `pyproject.toml`.
- Direct dependencies use bounded ranges.
- CI uses a supported Python version and installs the declared project.
- Dependency upgrades are isolated changes with tests.
- Production locks or constraints can be added when the deployment model is
  known.
