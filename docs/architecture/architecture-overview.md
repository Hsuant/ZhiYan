# ZhiYan Architecture Overview

Status: Phase 3 implemented locally, with production verification limits recorded
in the Phase 3 completion report.

## 1. Architectural Goal

Establish a small application core that can host confirmed business modules
without forcing a specific domain, database, frontend, or external provider.

The architecture is a **modular monolith**. One deployable Python process owns
the application lifecycle. Business capabilities will be separated by module
boundaries rather than network boundaries.

## 2. System Context

The current system contains:

```text
Client or operator
        |
        v
FastAPI application
  |-- health endpoints
  |-- configuration
  |-- logging and request correlation
  |-- error handling
  |-- identity module
  |-- learning module
  |-- knowledge module
  |-- resource module
  |-- controlled AI module
  |-- analytics and recommendation read/application services
  |-- PostgreSQL/SQLAlchemy persistence
  |-- Alembic migrations
  `-- server-hosted Web workspace
```

PostgreSQL is the production external dependency. Local deterministic AI and the
rule planner have no external network dependency. External AI, email, storage,
and integrations still require approved adapters.

## 3. Package Responsibilities

| Package | Responsibility | May depend on |
| --- | --- | --- |
| `zhiyan.bootstrap` | Composition root, application factory, lifespan | `core`, `shared`, `plugins`, and approved modules/adapters |
| `zhiyan.core` | Configuration, logging, base errors, process-wide technical policy | Python standard library and approved foundational libraries |
| `zhiyan.shared` | Stable, narrowly shared API primitives | `core` |
| `zhiyan.modules` | Confirmed business capabilities | `core`, `shared`, and its own public contracts |
| `zhiyan.infrastructure` | Adapters for databases, providers, and external systems | `core`, domain ports, and third-party SDKs |
| `zhiyan.plugins` | Plugin contracts and lifecycle types | `core` |
| `zhiyan.api` | Process-level routes such as health | `core` and `shared` |

Identity and Learning modules exist. Their internal structures follow the
module design standard.

Phase 3 also contains Knowledge and Resource bounded contexts. AI integration,
analytics, and recommendations are implemented as controlled application
capabilities without granting providers direct database or domain access.

## 4. Dependency Direction

The stable direction is:

```text
bootstrap -> api / modules / infrastructure / plugins
modules -> core / shared
infrastructure -> core / module ports
plugins -> core
shared -> core
core -> standard library
```

Rules:

1. `core` must not import `bootstrap`, `modules`, `infrastructure`, or
   `plugins`.
2. A business module must not import another module's `domain`,
   `application`, `infrastructure`, or private helpers.
3. Cross-module collaboration uses an explicit public contract or a domain
   event.
4. Infrastructure implements interfaces owned by the module, not the reverse.
5. The bootstrap package is the only composition root.
6. Route handlers do not contain persistence or long-running business logic.

## 5. Future Module Shape

A confirmed module may use this shape only when it needs all layers:

```text
modules/<capability>/
  domain/
  application/
  ports/
  adapters/
  api/
  __init__.py
```

The layers are not mandatory for a trivial module. Create only the layers that
carry real behavior.

### Domain

- Entities, value objects, domain rules, and domain events.
- No FastAPI, ORM, HTTP, or provider SDK imports.

### Application

- Use cases, orchestration, transaction boundaries, and authorization checks.
- Depends on domain and module-owned ports.

### Ports

- Narrow interfaces for persistence and external providers.
- Types are owned by the module that uses them.

### Adapters

- Concrete database, SDK, or storage implementations.
- May be placed in the module or in `infrastructure` when shared at the process
  level.

### API

- Request/response schemas, route mapping, and dependency injection.
- Converts transport models to application inputs and outputs.

## 6. Runtime Architecture

### Startup

1. Load and validate typed settings.
2. Configure logging.
3. Create the FastAPI application.
4. Register error handlers and middleware.
5. Register process-level routes.
6. Register approved modules and adapters.
7. Initialize resources with explicit cleanup in the application lifespan.

Business logic must not live in `main.py`.

### Configuration

- Environment variables use the `ZHIYAN_` prefix.
- Local `.env` loading is supported for development.
- Environment-specific values are not selected by branching business code.
- Production rejects insecure CORS wildcards.

### Logging

- Local logs are human-readable.
- Production logs are JSON lines.
- Request IDs use a collision-resistant value.
- Request bodies, credentials, tokens, and sensitive fields are never logged
  by default.

### Error Handling

All externally returned errors use one envelope:

```json
{
  "error": {
    "code": "APP_ERROR_CODE",
    "message": "Safe external message",
    "request_id": "request-correlation-id"
  }
}
```

Unknown exceptions return a generic internal error while the server log keeps
the diagnostic stack trace.

### Health

- `/health/live` reports whether the process is alive.
- `/health/ready` reports whether required dependencies are ready.
- Readiness verifies database connectivity and the migrated P0 schema.

## 7. Data and State

Accounts, sessions, learning plans, versions, tasks, progress, assessments,
adjustments, recommendations, knowledge nodes/relations, resources, AI execution
records, and domain events are persisted. Startup does not mutate schema.
Readiness checks the expected tables and reports migration-required when absent.

## 8. Security Boundary

- No dynamic plugin code execution.
- No wildcard CORS with credentials.
- No trust in client-provided identity once authentication is introduced.
- Future external providers sit behind module-owned ports.
- Plugin permissions are explicit and deny by default.

## 9. Deployment Architecture

One Python process serves the REST API and Web workspace. Production requires
PostgreSQL. Local development defaults to a file-backed SQLite database for
convenience, while production rejects non-PostgreSQL URLs.

## 10. Evolution Rules

- Add modules only from confirmed requirements.
- Extract a service only after measured isolation, scaling, or team ownership
  needs.
- Introduce Redis only after a verified cache, queue, or shared-state need.
- Introduce event-driven integration only when asynchronous behavior or module
  decoupling justifies it.
- Keep the HTTP contract versioned before external clients depend on it.
