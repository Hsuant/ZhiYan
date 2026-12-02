# ZhiYan Requirements Baseline

Status: Phase 1 baseline.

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

| ID | Question |
| --- | --- |
| REQ-Q01 | What user problem does ZhiYan solve, and how is success measured? |
| REQ-Q02 | Who is the primary user and what is the primary end-to-end workflow? |
| REQ-Q03 | What inputs, outputs, and domain entities are essential? |
| REQ-Q04 | Which data is sensitive, regulated, or subject to retention limits? |
| REQ-Q05 | Does the first release require accounts, roles, and permissions? |
| REQ-Q06 | Is the first release an API, web application, desktop application, or mixed product? |
| REQ-Q07 | What deployment environment and availability target are required? |
| REQ-Q08 | Are external AI or paid services allowed, and under what cost constraints? |
| REQ-Q09 | Which jurisdictions and languages must be supported? |
| REQ-Q10 | What commercial model and licensing exceptions apply beyond the current noncommercial license? |

## 4. Medium-Priority Candidate Requirements

These are not approved:

- User authentication and organization-level authorization.
- Persistent relational data storage.
- Background jobs and asynchronous processing.
- File ingestion and document processing.
- Search and retrieval.
- Provider-independent AI assistance.
- Audit history and workflow replay.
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

- The foundation must start quickly without external services.
- Health endpoints must respond from process state only.
- Concrete latency targets require an approved workload.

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

- No data layer is selected until requirements exist.
- Future migrations must be versioned and reviewed.

### Availability

- Phase 1 has no external dependency in readiness.
- Availability targets are pending product confirmation.

### Internationalization and Localization

- API error codes are language-neutral.
- User-facing language and localization scope are unconfirmed.
