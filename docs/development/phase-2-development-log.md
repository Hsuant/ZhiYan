# ZhiYan Phase 2 Development Log

Date: 2026-12-02, Asia/Shanghai.

## Product Decision

The product owner supplied the approved P0 baseline: individual learners,
goal-to-path workflow, email accounts, resource ownership, PostgreSQL, Web plus
REST API, and rule-first path generation with optional AI.

## Architecture

- Added ADR-0004: Identity and Learning bounded contexts.
- Added ADR-0005: PostgreSQL/SQLAlchemy/Alembic and opaque sessions.
- Added ADR-0006: server-hosted Web and rule-first generation.
- Kept the modular monolith and existing dependency direction.

## Implementation

- Identity domain, service, repositories, HTTP schemas, and routes.
- PBKDF2 password hashing and hashed opaque sessions.
- Learning plan aggregate with path versions, tasks, progress, assessments, and
  adjustments.
- Deterministic Python/generic path planner with time-budget warnings.
- SQLAlchemy persistence and Alembic initial migration.
- Authenticated process middleware with owner-scoped resource access.
- Responsive Web workspace for account, dashboard, creation, execution,
  assessment, adjustment, and account data control.

## Verification and Corrections

- Added migration, authorization, business-rule, and complete-loop tests.
- Added SQLite foreign-key enforcement for tests.
- Fixed asynchronous form reset in the plan creation page.
- Verified the complete flow through the actual browser and database.

## Remaining Work

- Execute PostgreSQL-specific integration and load tests in the deployment
  environment.
- Approve and implement an external AI adapter, email delivery, monitoring, and
  backup operations.
- Implement P1 plan editing for stage order and task estimates.
