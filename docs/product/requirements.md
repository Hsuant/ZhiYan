# ZhiYan Requirements Baseline

Status: Phase 2 P0 baseline approved by the product owner on 2026-12-02.

## 1. Requirement Status Definitions

- **Confirmed**: explicitly required or directly necessary for the phase.
- **Pending confirmation**: important, but not approved.
- **Candidate**: possible future scope.
- **Long-term**: not planned for near-term delivery.
- **Out of scope**: explicitly excluded from the current phase.

## 2. Confirmed Requirements

### Product and Governance

| ID | Requirement |
| --- | --- |
| PRD-001 | ZhiYan must remain an independent product with its own naming and design. |
| PRD-002 | Reference-project business models and UI structures must not be adopted without a ZhiYan requirement. |
| PRD-003 | Unconfirmed ideas must be documented as assumptions, not implemented as business features. |
| PRD-004 | Third-party code and assets may only be used after license and notice review. |
| PRD-005 | ZhiYan is licensed under CC BY-NC 4.0; commercial use requires prior written permission. |

### Engineering Foundation

| ID | Requirement |
| --- | --- |
| ENG-001 | The project must have a clean application startup entry point. |
| ENG-002 | Configuration must be environment-based and independent from business logic. |
| ENG-003 | Secrets must not be committed or embedded in source code. |
| ENG-004 | Logging must include correlation context and avoid sensitive payloads. |
| ENG-005 | API errors must use stable, safe external representations. |
| ENG-006 | The service must expose liveness and readiness checks. |
| ENG-007 | Unit, integration, configuration, startup, and architecture checks must be runnable locally. |
| ENG-008 | Module dependency direction and plugin security boundaries must be documented. |
| ENG-009 | A local virtual environment and CI workflow must be defined. |
| ENG-010 | The initial repository must not contain unapproved business modules. |

## 3. High-Priority Pending Requirements

The Phase 2 product decisions resolve the first domain questions:

| ID | Resolution |
| --- | --- |
| REQ-Q01 | Turn a personal learning goal into an executable, trackable, and verifiable path. |
| REQ-Q02 | Primary user: individual self-directed learners. Primary P0 workflow: goal, path, task, assessment, adjustment. |
| REQ-Q03 | Core data: accounts, goals, plans, path versions, stages, tasks, progress, assessments, adjustments. |
| REQ-Q04 | Learning goals, notes, and progress are private medium-sensitivity data. |
| REQ-Q05 | Learner accounts and resource ownership are required; complex RBAC is not. |
| REQ-Q06 | First release is a responsive Web application plus REST API. |
| REQ-Q07 | PostgreSQL and a modular monolith are selected; availability target is 99.5% monthly. |
| REQ-Q08 | Configurable AI is allowed as an optional provider; rule generation is the required fallback. |
| REQ-Q09 | Initial user interface is Simplified Chinese. |
| REQ-Q10 | Commercial and public-distribution licensing remain owner/legal decisions. |

## 4. Medium-Priority Candidate Requirements

Still not approved for the current P0:

- Background jobs and asynchronous processing.
- File ingestion and document processing.
- Search and retrieval.
- External email delivery and email verification.
- External AI provider execution.
- Plugin discovery and installation.
- Web administration interface.

## 5. Long-Term Requirements

- Multi-tenant governance when an organization model is confirmed.
- Plugin marketplace or ecosystem, only after a threat model exists.
- Horizontal scaling or service extraction, only after measured need.
- Advanced observability with metrics, tracing, and alerting.
- Data residency and compliance controls for confirmed markets.

## 6. Explicitly Out of Scope for Phase 1

- Learning-path, assessment, recommendation, knowledge-base, chatbot, or
  productivity business features.
- Database schemas and migrations.
- Frontend application and visual design.
- Authentication implementation.
- Redis, queues, and background workers.
- Dynamic plugin loading or arbitrary third-party code execution.
- External AI provider integration.
- Production deployment and public network access.
- Kubernetes, service mesh, and microservice decomposition.

## 7. Non-Functional Requirements

### Performance

- Normal APIs, path queries, progress writes, and authentication target P95 at
  or below 500 ms in the eventual deployment.
- Path generation targets 30 seconds or less; rule generation is immediate.
- The MVP acceptance target is 50 concurrent active requests.
- These targets require deployment load testing and are not local claims.

### Security

- Deny by default for CORS and future authorization.
- No wildcard CORS with credentials.
- Do not return stack traces or secret values to clients.
- Validate configuration at startup.

### Maintainability

- One package, one application, and explicit module boundaries.
- Public interfaces must be typed.
- Business rules must not accumulate in the application factory.

### Extensibility

- Business capabilities enter through documented modules.
- Optional providers enter through ports and adapters.
- Plugin contracts must include identity, version, dependencies, lifecycle, and
  health state before loading is implemented.

### Testability

- The application factory must accept injected settings.
- Minimal behavior must be testable without network, database, or AI services.
- Architecture constraints must be machine-checked where practical.

### Observability

- Every request receives a correlation ID.
- Logs must be structured and include request context.
- Internal errors must retain diagnostic detail in server logs.

### Deployability

- The package must build as a Python wheel.
- Local operation must require only the Python environment and installed
  project dependencies.
- Windows development must use documented PowerShell commands.

### Data Reliability

- Business writes commit transactionally and are queryable after success.
- Schema changes use Alembic migrations.
- Application startup does not mutate schema.

### Availability

- Readiness verifies database connectivity and expected schema presence.
- Monthly availability target: 99.5% for the approved deployment.

### Internationalization and Localization

- API error codes are language-neutral.
- The initial Web interface is Simplified Chinese.
