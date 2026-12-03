# ZhiYan Architecture Decision Index

| ADR | Decision | Status |
| --- | --- | --- |
| [ADR-0001](adr/0001-modular-monolith.md) | Use a modular monolith and explicit dependency direction. | Accepted for Phase 1 |
| [ADR-0002](adr/0002-python-fastapi-foundation.md) | Use Python 3.11, FastAPI, and Pydantic v2 for the application shell. | Accepted for Phase 1 |
| [ADR-0003](adr/0003-defer-data-frontend-ai-plugin-runtime.md) | Defer database, frontend, AI integration, and plugin runtime. | Accepted for Phase 1 |
| [ADR-0004](adr/0004-first-bounded-contexts.md) | Establish Identity and Learning bounded contexts. | Accepted |
| [ADR-0005](adr/0005-persistence-and-authentication.md) | Use PostgreSQL, SQLAlchemy, Alembic, and opaque sessions. | Accepted |
| [ADR-0006](adr/0006-web-delivery-and-rule-planner.md) | Serve a no-build Web client and use rule-first path generation. | Accepted |
| [ADR-0007](adr/0007-controlled-ai-and-extension-boundaries.md) | Use controlled AI adapters and static extension boundaries. | Accepted |

## Decision Principles

- Decisions that affect module boundaries or data ownership require an ADR.
- An ADR records context, alternatives, consequences, and review triggers.
- Superseded ADRs remain in history and are never rewritten as if the original
  decision did not exist.
- Low-risk local implementation choices can be recorded in code review or
  design notes instead of a new ADR.

## Required Future ADRs

Create a new ADR before implementing any of the following:

- First domain model and module decomposition.
- Database engine, schema ownership, and migration policy.
- Authentication provider and authorization model.
- Frontend framework and API contract strategy.
- External AI or paid-service integration.
- Plugin discovery, signing, sandboxing, and permission model.
- File ingestion, object storage, and malware scanning.
- Background jobs, message broker, or event bus.
- Production deployment and secret management.
