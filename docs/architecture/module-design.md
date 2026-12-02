# ZhiYan Module Design Standard

## 1. Definition

A module is a business capability with an owned model, rules, application
workflows, and public contract. A technical folder such as `utils` or `common`
is not a business module.

No business module is created until a product requirement identifies a stable
responsibility.

## 2. Required Module Metadata

Each confirmed module should document:

- Name and purpose.
- Owner.
- Confirmed requirements.
- Public commands and queries.
- Domain entities and invariants.
- Data ownership.
- External dependencies.
- Published events.
- Consumed contracts.
- Security and permission rules.
- Test strategy.

## 3. Recommended Internal Structure

Use only the layers that contain real behavior:

```text
modules/<capability>/
  __init__.py
  domain/
  application/
  ports/
  adapters/
  api/
```

### Domain

Contains entities, value objects, domain services, policies, and events.

Must not import:

- FastAPI.
- ORM frameworks.
- Provider SDKs.
- Other modules' internals.

### Application

Contains use cases and transaction boundaries. It coordinates domain objects
and ports.

### Ports

Contains interfaces owned by the module. Ports should describe the smallest
capability needed, not a generic repository for every entity.

### Adapters

Implements ports using databases, external providers, or local infrastructure.
Provider-specific exceptions must be translated at the adapter boundary.

### API

Contains transport schemas, routes, and mapping. It must not implement domain
rules.

## 4. Public Contract

A module exposes a small public surface, normally in its `__init__.py` or a
dedicated `contracts.py`:

- Application command/query interfaces.
- Public DTOs or result types.
- Domain events intentionally published for other modules.

Everything else is internal.

## 5. Dependency Rules

Allowed:

```text
module API -> module application -> module domain
module application -> module ports
module adapters -> module ports + domain
other module -> public contract only
bootstrap -> public module contract + application factory
```

Forbidden:

```text
domain -> FastAPI / ORM / SDK
application -> another module's private classes
module -> bootstrap
adapter -> route handler
route handler -> raw external SDK
core -> concrete business module
```

## 6. Cross-Module Collaboration

Choose in this order:

1. Direct call through a narrow public application interface.
2. Domain event when asynchronous or temporal decoupling is required.
3. Shared kernel only when the type is truly stable and product-wide.

Do not create a shared abstraction for two similar-looking pieces of code
unless they have the same semantic owner and change for the same reason.

## 7. Error Boundaries

- Domain errors express violated business rules.
- Application errors express use-case failures.
- Adapter errors are translated from provider-specific exceptions.
- API errors map to stable public codes and safe messages.
- Unexpected errors are logged with trace context and returned generically.

## 8. Data Ownership

- One module owns each persistent aggregate.
- Other modules access data through a contract, not by querying another
  module's tables.
- Cross-module transactions require explicit design approval.
- Reports or projections must be identified as read models.

## 9. Testing

Each module requires:

- Domain rule unit tests.
- Application use-case tests with fake ports.
- Adapter integration tests when an adapter exists.
- API contract tests for exposed routes.
- Authorization tests when access rules exist.

## 10. Architecture Checks

Phase 1 includes a test that prevents `core` from importing higher-level
packages. Future modules must extend this test with import rules for public
contracts and forbidden cross-module internals.
