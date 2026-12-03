# ADR-0006: Server-Hosted Web and Rule-First Path Generation

Status: Accepted.

Date: 2026-12-02.

## Context

The first release is a Web application plus REST API. It must work when an
external AI provider is unavailable. The product owner allowed a configurable
AI provider but did not require one for the P0 acceptance path.

## Decision

- Serve a responsive, no-build Web client from the FastAPI process at `/app/`.
- Keep the Web client dependent only on the versioned REST API.
- Use semantic HTML, CSS, and browser JavaScript rather than a speculative
  frontend framework migration.
- Generate the first path with a deterministic rule-based planner.
- Define the planner port separately from business rules.
- Do not call an external AI provider by default or present rules as AI output.

## Consequences

- The core path remains available with no external dependency.
- The initial deployment remains one process and one database.
- The browser client has no separate build pipeline.
- A future AI adapter must validate structured output and degrade to the rule
  planner.
- A future frontend framework requires a new measured need and architecture
  decision.
