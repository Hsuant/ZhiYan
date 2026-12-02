# ADR-0003: Defer Data, Frontend, AI, and Plugin Runtime

Status: Accepted for Phase 1.

Date: 2026-12-02.

## Context

The project has no confirmed domain, entities, user journey, interface, data
classification, AI use case, or plugin trust model. Adding these technologies
now would create architecture without evidence.

## Problem

Should Phase 1 include placeholders or working infrastructure for likely future
capabilities?

## Decision

Do not implement or install:

- A relational database or ORM.
- Database migrations.
- A frontend framework.
- Redis or a queue.
- External AI SDK integration.
- Plugin discovery or dynamic loading.
- Docker or Kubernetes deployment.

Document the principles and contracts needed to evaluate them later.

## Alternatives Considered

### Create Empty Placeholder Modules

Rejected because empty modules create false boundaries and maintenance
obligations without behavior.

### Install Likely Dependencies Now

Rejected because it increases attack surface, disk usage, version churn, and
the temptation to design around tools rather than requirements.

### Build a Reference-Project-Style Prototype

Rejected because it would import a business model that ZhiYan has not approved.

## Consequences

Positive:

- No speculative schema or UI.
- Faster and more reliable Phase 1 verification.
- Product discovery can change direction without undoing code.

Negative:

- Later phases must make explicit architecture decisions.
- Initial demos are API-only.
- Some reusable integration work starts later.

## Review Triggers

Add a new ADR when:

- The first persistent aggregate is approved.
- A user-facing interface is required.
- Sensitive data collection is approved.
- An AI capability has acceptance criteria, data policy, and cost bounds.
- A plugin extension use case and threat model are approved.
