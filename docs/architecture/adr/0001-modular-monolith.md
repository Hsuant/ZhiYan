# ADR-0001: Modular Monolith

Status: Accepted for Phase 1.

Date: 2026-12-02.

## Context

ZhiYan starts from an empty directory with no confirmed business domain. The
first architecture must remain small, testable, and capable of hosting future
modules without committing to distributed operations.

## Problem

How should the initial application be separated so that future business
capabilities can evolve independently without paying the cost of microservices
or relying on an unstructured codebase?

## Decision

Use one deployable modular monolith:

- One Python process and one application boundary.
- Capabilities will be organized as modules with explicit public contracts.
- Domain, application, ports, adapters, and API layers are introduced only when
  a module has real behavior.
- The application composition root is separate from business logic.
- Cross-module access to internal implementation is prohibited.

## Alternatives Considered

### Microservices

Rejected for Phase 1 because there is no independent deployment, scaling, or
team ownership requirement. It adds network, observability, deployment, and
data-consistency costs before any domain exists.

### Unstructured Single Package

Rejected because route, service, and persistence concerns would be free to
bleed together and become difficult to reverse.

### Clean Architecture Applied Fully to Every Module

Deferred because empty abstraction layers would add ceremony without behavior.
The principles are retained, but layers are created only when justified.

## Consequences

Positive:

- Low operational cost.
- Simple local development and tests.
- A single transaction boundary can be used when persistence is introduced.
- Modules can later be extracted if evidence supports it.

Negative:

- Module discipline must be enforced by review and architecture tests.
- A shared runtime can create coupling if public contracts are not respected.
- The process is a single deployment failure domain.

## Review Triggers

- A module needs an independent release cadence.
- A measured scaling bottleneck requires process isolation.
- Team ownership creates a clear service boundary.
- Regulatory or availability requirements demand isolation.
- A module's data ownership cannot be kept coherent within the monolith.
