# ADR-0002: Python and FastAPI Foundation

Status: Accepted for Phase 1.

Date: 2026-12-02.

## Context

The project needs a minimal HTTP service foundation with configuration,
validation, logging, error handling, tests, and a future path to modules. The
specified workstation provides Python 3.11 and already has compatible FastAPI
and Pydantic packages.

No end-user web interface, database, or AI requirement is confirmed.

## Problem

Which runtime should provide the first testable application shell without
locking ZhiYan into an unconfirmed product domain?

## Decision

Use:

- Python 3.11 as the initial runtime.
- FastAPI for HTTP routing and OpenAPI generation.
- Uvicorn for the ASGI process.
- Pydantic v2 for validation and settings.
- pytest, Ruff, and mypy for quality checks.

The selected stack is an application shell, not a statement that every future
capability belongs in one HTTP service.

## Alternatives Considered

### Node.js and TypeScript

Rejected for the initial service because the supplied project environment and
requested backend evaluation center on Python, and there is no confirmed
frontend requirement.

### Django

Rejected for Phase 1 because the full-stack framework includes persistence and
admin assumptions that precede the domain design. It remains a valid option if
a later requirement strongly favors its ecosystem.

### Flask

Rejected because explicit typed contracts and OpenAPI integration are stronger
in the selected FastAPI path.

### Litestar

Retained as a credible alternative, but not selected without a concrete
advantage over the installed and requested FastAPI stack.

## Consequences

Positive:

- Small service footprint.
- Typed transport and configuration contracts.
- Fast local feedback.
- Strong fit for API-first development.

Negative:

- Python deployment and dependency packaging must be managed carefully.
- FastAPI does not enforce domain layering.
- The async model can be misused if blocking adapters are added carelessly.
- The supplied Python 3.11.0 patch needs eventual upgrade.

## Review Triggers

- A confirmed product requires CPU-bound workloads that need another runtime.
- Frontend and backend languages become a material source of duplicated
  contracts.
- FastAPI no longer supports the pinned Python line.
- A required library is incompatible with the selected versions.
