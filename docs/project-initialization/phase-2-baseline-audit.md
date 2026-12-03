# ZhiYan Phase 2 Baseline Audit

> Historical note: this audit preceded the product owner decision supplied on
> 2026-12-02. The blocker was later resolved; current scope is recorded in
> [business-scope.md](../domain/business-scope.md).

Audit date: 2026-12-02, Asia/Shanghai.

Audited revision: `e54dbfb05e40f6b3ddc3810fc347b5e9efd1920e`.

## 1. Audit Conclusion

Phase 1 delivered a working engineering foundation, not a business system.
The repository has no confirmed product domain, primary user, end-to-end
business workflow, persistent business model, authorization model, or
frontend requirement.

Phase 2 can proceed with audit, scope classification, and blocker
documentation. Business implementation must stop until the product owner
confirms the inputs listed in
[business-scope.md](../domain/business-scope.md).

The decision to stop is required by the Phase 2 instruction: unconfirmed
business requirements must not be converted into domain models or features.

## 2. Delivered by Phase 1

- FastAPI application factory and Uvicorn entry point.
- Environment-based settings with startup validation.
- Local and production logging modes with request correlation IDs.
- Stable external error envelope.
- Liveness and readiness endpoints.
- Explicit package dependency direction.
- Plugin contract types without a plugin runtime.
- Unit, integration, and architecture tests.
- Ruff, mypy, pytest, wheel build, and GitHub Actions configuration.
- Product assumptions, architecture, data, security, development, and
  deployment documents.

No business module, database table, migration, user account, business API,
frontend, AI integration, queue, or plugin loader exists.

## 3. Actual Technology Stack

The following versions were observed from the project environment:

| Technology | Observed version or setting |
| --- | --- |
| Python | 3.11.0 |
| FastAPI | 0.165.0 |
| Pydantic | 2.14.4 |
| Pydantic Settings | 2.16.3 |
| Uvicorn | 0.55.0 |
| pytest | 9.2.0 |
| Ruff | 0.17.6 |
| mypy | 1.20.2 |
| Packaging | setuptools and wheel |

The Python version is within the declared `>=3.11,<3.13` range, but 3.11.0 is
an early patch release and should be upgraded before production use.

## 4. Actual Directory Structure

```text
ZhiYan/
|-- .github/workflows/ci.yml
|-- docs/
|   |-- api/
|   |-- architecture/
|   |-- database/
|   |-- deployment/
|   |-- development/
|   |-- product/
|   |-- project-initialization/
|   |-- reference-analysis/
|   |-- roadmap/
|   `-- security/
|-- scripts/
|-- src/zhiyan/
|   |-- api/
|   |-- bootstrap/
|   |-- core/
|   |-- infrastructure/
|   |-- modules/
|   |-- plugins/
|   `-- shared/api/
|-- tests/
|   |-- architecture/
|   |-- integration/
|   `-- unit/
`-- pyproject.toml
```

`src/zhiyan/modules` and `src/zhiyan/infrastructure` contain package
documentation only. They do not contain business or adapter implementations.

## 5. Application Startup

The documented local startup command is:

```powershell
.\.venv\Scripts\python.exe -m uvicorn zhiyan.main:app --reload
```

For this audit, the application was started without reload on
`127.0.0.1:8766`. Both `/health/live` and `/health/ready` returned HTTP 200.
The process was stopped after verification.

## 6. Existing Modules and Responsibilities

| Package | Responsibility |
| --- | --- |
| `zhiyan.bootstrap` | Settings loading, app construction, lifecycle, middleware and route registration |
| `zhiyan.core` | Settings, logging, request context, and base application errors |
| `zhiyan.shared.api` | HTTP error handlers and request correlation middleware |
| `zhiyan.api` | Process health routes |
| `zhiyan.plugins` | Declarative plugin manifest and lifecycle contracts |
| `zhiyan.modules` | Empty placeholder for confirmed business modules |
| `zhiyan.infrastructure` | Empty placeholder for approved shared adapters |

The implemented package boundaries are technical. They are not domain
bounded contexts.

## 7. Existing Data Storage Capability

No persistence exists:

- No database dependency.
- No ORM models.
- No migration environment.
- No repository or unit-of-work implementation.
- No business data schema.
- Readiness has no external dependency.

The existing data and migration documents contain principles and decision
triggers only.

## 8. Existing Test and Quality Capability

The repository contains 20 tests:

- 2 architecture tests.
- 6 integration tests.
- 12 unit tests.

The audit reran the quality gates successfully:

- `ruff format --check`: PASS, 54 files already formatted.
- `ruff check`: PASS.
- `mypy src`: PASS, 19 source files.
- `pytest`: PASS, 20 tests.
- wheel build: PASS, `zhiyan-0.1.0-py3-none-any.whl`.
- runtime startup and both health endpoints: PASS.

There are no domain, persistence, business API, authorization, or business
end-to-end tests because those capabilities do not exist.

## 9. Current Architectural Limitations

1. Business requirements are absent, so domain boundaries cannot be derived
   from evidence.
2. The current `BusinessError` type is a generic HTTP mapping primitive. It
   must not be treated as a domain exception model.
3. Architecture tests cover only the `core` dependency direction and reference
   branding. Cross-module private import rules have no modules to inspect yet.
4. The GitHub Actions workflow exists but was not verified on a hosted runner
   during this audit.
5. Unknown-exception handling is implemented but does not have a dedicated
   automated test.
6. The package uses bounded dependency ranges without a production lock file.
7. The local Python patch version, limited D: free space, and absent WSL remain
   environment constraints.
8. The license content and attribution identity inconsistency documented in
   Phase 1 remain unresolved for public distribution.

## 10. Issues to Resolve Before Domain Implementation

The following are hard blockers:

1. Confirm the user problem and measurable product outcome.
2. Confirm the primary user and their authority over accessed data.
3. Confirm one end-to-end business workflow with acceptance criteria.
4. Confirm the essential concepts, inputs, outputs, and lifecycle states.
5. Confirm data sensitivity, retention, deletion, and audit requirements.
6. Confirm whether authentication or resource authorization is required.
7. Confirm whether the first interface is API-only or includes a frontend.
8. Confirm the first release's non-functional targets.

Until these are confirmed, a truthful Phase 2 cannot satisfy the acceptance
criterion requiring a real P0 business loop.
