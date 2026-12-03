# ZhiYan Phase 3 Audit Report

Audit date: 2026-12-02, Asia/Shanghai.

## 1. Method

The audit inspected the actual source tree, Phase 2 reports, domain entities,
application services, persistence adapters, API routes, migrations, Web client,
and automated tests. It also executed the quality gates from the project virtual
environment.

Commands executed:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m mypy src
```

Results at audit start:

- pytest: 39 passed.
- Ruff lint: passed.
- Ruff format: passed, 120 files checked.
- mypy strict: passed, 51 source files.

## 2. Current Architecture

- Modular monolith: one FastAPI process serves API and a no-build Web client.
- Identity and Learning bounded contexts are implemented.
- SQLAlchemy 2.x persistence is separated from domain entities.
- Alembic owns schema creation and upgrade.
- PostgreSQL is the production target; SQLite is used for local integration
  tests.
- Application services own transaction boundaries and owner-scoped access.
- The rule planner is deterministic and has no external AI dependency.

## 3. Verified Phase 2 Capabilities

The following capabilities are present in real code and covered by tests:

- Registration, login, opaque sessions, logout, profile update, and account
  deletion.
- Owner-isolated plan creation, idempotent replay, listing, retrieval, rename,
  export, and deletion API.
- Rule-generated draft plans, confirmation, stage activation, task start and
  completion, notes attached to completion records, and assessments.
- Path adjustment suggestions and immutable version history.
- Stable error responses, request IDs, health checks, and schema readiness.
- Responsive Web login, plan creation, path execution, assessment, adjustment,
  profile, export, and account deletion.

## 4. Real Code Verification

The Phase 2 completion report is materially accurate for the implemented P0
scope. The file-backed integration test executes the persisted loop from
registration through assessment and path versioning. Cross-user reads and
writes are denied with a non-leaking not-found response.

The following report statements remain environment-limited:

- PostgreSQL runtime migration and integration were not executed.
- Performance and concurrency targets were not measured in a representative
  deployment.
- Hosted CI execution was not verified locally.
- No external AI provider is implemented.

## 5. Core Workflow Verification

| Workflow step | Status | Evidence |
| --- | --- | --- |
| Register and login | Pass | Identity integration and domain tests |
| Create learning goal | Pass | P0 API and integration test |
| Capture level and time budget | Pass | Request schema and domain validation |
| Generate structured path | Pass | Rule planner unit test |
| Confirm and save path | Pass | P0 integration test |
| View learning tasks | Pass | Plan API and Web client |
| Update task status | Pass | P0 integration test |
| Save learning progress | Pass | Persistent progress records |
| Submit stage assessment | Pass | P0 integration test |
| Generate follow-up suggestion | Pass | Domain and integration tests |
| View path adjustment history | Pass | Version list in plan response |
| Isolate user data | Pass | Cross-user denial tests |

## 6. Gaps Found

### P0

No unresolved P0 defect was found in the implemented Phase 2 scope.

### P1

- The Web client has no separate plan-management, assessment-center, analytics,
  or task-detail workflow.
- Plan lifecycle only supports draft, active, completed, and archived; pause and
  restore are absent.
- Task notes cannot be edited independently before completion.
- Learning time is not recorded, so time-based analytics would be fabricated if
  added without a new field.
- Recommendations are not persisted and do not record accept/reject outcomes.
- Cross-user isolation lacks tests for every newly planned resource and AI
  endpoint.
- The application has no AI execution boundary, structured-output validation,
  quota, or provider fallback.
- There is no knowledge structure, prerequisite graph, resource association, or
  analytics service.

### P2

- The Learning aggregate persistence mapping repeatedly merges every nested row.
  This is correct for the current size but will need measured optimization for
  very large histories.
- Plan list loading eagerly loads full versions and tasks before producing
  summaries.
- Asset management is a single unversioned CSS and JavaScript bundle.
- Domain events are documented but not implemented.
- Plugin contracts are design-only and have no static registry or lifecycle
  enforcement.

### P3

- No cache, background queue, Docker deployment, or external object storage.
- No production backup, monitoring, retention automation, or secret manager.

## 7. Security Review

Implemented controls:

- Password hashing, opaque session tokens, token hashes, expiry, and revocation.
- HttpOnly, SameSite session cookie and production Secure flag.
- Bearer or cookie authentication resolved through middleware.
- Owner-scoped plan lookup and mutation.
- CORS wildcard rejection and safe error envelopes.
- Structured URL validation is required for new resources.

Open risks:

- No login rate limiter.
- No CSRF token is required because state-changing requests use SameSite cookies
  and the product currently serves a first-party client; this still needs a
  production threat-model decision.
- PostgreSQL runtime behavior and production TLS were not verified.
- External AI privacy, retention, and provider policy are not approved or
  configured.

## 8. Performance Review

- Current indexes cover owner/timestamp list access and aggregate foreign keys.
- No representative P95 or concurrency results exist.
- Analytics must aggregate persisted records and avoid pretending estimated task
  duration is measured study time.
- AI calls must remain outside domain code and use bounded timeout and retries.

## 9. Reusable Components

- Identity service, middleware, session model, and error handling.
- Learning aggregate and version-cloning rules.
- SQLAlchemy unit of work and migrations.
- Rule planner as deterministic fallback.
- Existing Web design tokens, form controls, loading/empty states, and toast.
- Quality-gate scripts and architecture dependency tests.

## 10. Phase 3 Decision

Milestone 0 can close with no P0 blocker. Phase 3 will add missing capabilities
incrementally while preserving the Phase 2 API and data. External AI remains
disabled by default; a deterministic provider is the operational fallback.

Dynamic third-party plugin loading is explicitly out of scope because signing,
sandboxing, and trust boundaries are not approved. Phase 3 will provide a static
provider registry and controlled extension contracts instead.

