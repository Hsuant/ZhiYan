# ZhiYan Implementation Roadmap

## Guiding Rule

No phase starts a capability whose requirement is still marked pending unless
the phase explicitly includes product discovery.

## Phase A: Initialization and Architecture Foundation

**Status:** Completed in this phase, subject to final verification.

**Goal:** Establish independent engineering, product, architecture, and quality
baselines.

**Scope:**

- Environment audit.
- Reference analysis.
- Product assumption baseline.
- Technology selection.
- API application shell.
- Configuration, logging, errors, and health checks.
- Module and plugin contracts.
- Development, security, and data principles.
- Local checks and CI.

**Deliverables:**

- Repository structure and documentation.
- Installable Python package.
- Passing unit, integration, and architecture tests.
- Passing format, lint, type, and build checks.

**Acceptance:**

- Application starts locally.
- Health endpoints work.
- Tests and build run from documented commands.
- No speculative business module or persistent schema exists.

**Risks:**

- Business ambiguity.
- Early Python patch version.
- Low D: free space.
- Local network restrictions.

## Phase B: Core Domain Model and Basic Business Capabilities

**Goal:** Define the first confirmed domain boundary.

**Prerequisites:**

- Product problem, primary user, and first workflow confirmed.
- Domain glossary and data classification.
- ADR for the first module decomposition.

**Deliverables:**

- Domain model and invariants.
- Public module contract.
- Domain unit tests.
- Acceptance criteria for the first capability.

**Acceptance:**

- Every entity and rule traces to a confirmed requirement.
- Domain code has no framework or persistence dependency.

**Risk:** Designing for all possible future capabilities.

## Phase C: Core Application Services and Workflows

**Goal:** Implement confirmed use cases around the first domain.

**Prerequisites:**

- Stable domain model.
- Defined authorization and transaction needs.

**Deliverables:**

- Application services.
- Ports for external dependencies.
- API contracts.
- Use-case and contract tests.

**Acceptance:**

- Happy paths and failure paths are tested.
- No route handler contains domain logic.

## Phase D: Persistence and Data Management

**Goal:** Add persistence only for confirmed entities.

**Prerequisites:**

- Data architecture and database ADR.
- Retention, backup, and recovery requirements.
- Migration ownership.

**Deliverables:**

- Persistence adapters.
- Versioned migrations.
- Transaction boundaries.
- Integration tests with an isolated database.
- Backup and restore procedure.

**Acceptance:**

- Migrations run from a clean database and from the previous release.
- Application startup does not mutate schema.
- Cross-module table access is absent.

## Phase E: Product Interface

**Goal:** Build the first confirmed user interface.

**Prerequisites:**

- Approved user journey.
- Accessibility, localization, and device requirements.
- API contract stable enough for the interface.

**Deliverables:**

- User-facing application.
- Loading, empty, error, and recovery states.
- Frontend tests and build.
- Design and interaction baseline.

**Acceptance:**

- The interface supports the approved end-to-end workflow.
- Mock data is never presented as real data.
- Type and lint checks are not bypassed in production builds.

## Phase F: Module Expansion and Plugin Mechanism

**Goal:** Add extension capability only after a real integration use case.

**Prerequisites:**

- Plugin threat model and permission model.
- Loader, signing, and sandbox decision.

**Deliverables:**

- Plugin discovery and validation.
- Lifecycle management.
- Scoped configuration and permissions.
- Health and failure isolation.
- Upgrade and rollback behavior.

**Acceptance:**

- Invalid or failing plugins cannot corrupt the core process.
- Permission checks are enforced by the host.
- Dependency and code provenance are verifiable.

## Phase G: Intelligent and External Services

**Goal:** Add AI or provider integrations with approved use cases.

**Prerequisites:**

- Task-level acceptance criteria.
- Data-use and privacy review.
- Cost budget and rate limits.
- Provider abstraction and fallback policy.

**Deliverables:**

- Provider adapters behind ports.
- Evaluation dataset and quality metrics.
- Timeout, retry, circuit-breaker, and cost controls.
- Observability that excludes sensitive content.

**Acceptance:**

- The feature degrades explicitly when a provider is unavailable.
- No paid service is called by default tests.
- Users are not shown fabricated model output as verified fact.

## Phase H: Performance, Security, and Deployment

**Goal:** Prepare an approved production release.

**Prerequisites:**

- Deployment target and non-functional targets.
- Threat model and data classification.

**Deliverables:**

- Load and capacity results.
- Security review and dependency audit.
- Secret management.
- Deployment pipeline and rollback.
- Monitoring, alerting, and backups.

**Acceptance:**

- Recovery and rollback are exercised.
- Security controls match the data classification.
- Performance targets are measured, not assumed.

## Phase I: Release and Maintenance

**Goal:** Operate and evolve ZhiYan under an explicit support model.

**Deliverables:**

- Release process.
- Versioning and deprecation policy.
- Incident and support procedures.
- Dependency and migration cadence.
- Product metrics and feedback loop.

**Acceptance:**

- Ownership is explicit.
- Upgrade and incident runbooks are tested.
- Product changes continue to trace to validated requirements.

## Immediate Next Task

Phase 3 is implemented for the local product baseline. The next work is
environment verification and operational readiness:

1. Run the full Alembic chain and integration suite against PostgreSQL.
2. Run representative P95 and concurrent-request tests.
3. Approve external AI, data-use, retention, and cost controls.
4. Establish backup, recovery, retention, monitoring, and secret management.
5. Add a formal accessibility audit and true mobile-device emulation.
6. Resolve public licensing and attribution.
