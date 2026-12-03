# ADR-0004: Identity and Learning Bounded Contexts

Status: Accepted.

Date: 2026-12-02.

## Context

The product owner confirmed the first P0 workflow: convert a personal learning
goal into a structured, executable, trackable, and verifiable learning path.

The workflow includes account ownership, path versions, task execution,
assessments, and adjustments. These concerns have different access rules and
lifecycle language.

## Decision

Create two business modules:

- `identity`: accounts, password authentication, and opaque sessions.
- `learning`: learning goals, plans, path versions, stages, tasks, progress,
  assessments, and adjustment suggestions.

The `learning` module owns a `LearningPlan` aggregate. All task, path, progress,
assessment, and adjustment access is loaded through an owner-scoped plan
repository.

The modules communicate only through public application behavior or process
composition. Neither module imports another module's domain or adapters.

## Consequences

- Resource ownership is enforced by repository queries and application use
  cases.
- A cross-user request returns not found without revealing resource existence.
- The first implementation avoids a generic workflow engine or microservice.
- Future supporting contexts can be introduced only from confirmed needs.

## Alternatives Rejected

- One module for identity and all learning behavior would mix authentication
  and domain language.
- Seven independent services would add operational cost without current scale
  evidence.
- Independent Task and Assessment modules would fragment consistency around a
  single plan aggregate.
