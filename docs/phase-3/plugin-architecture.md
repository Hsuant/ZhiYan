# Phase 3 Extension Architecture

## Implemented

- Static plugin manifest with namespaced ID, version, dependencies, permissions,
  configuration schema, capability declarations, and error policy.
- Capability types for AI, content, assessment, resource, notification, and
  analytics adapters.
- Static registry with duplicate/API-version/capability validation.
- Failure-isolated health collection.
- Transactional domain event records for learning lifecycle events.

## Deliberately Not Implemented

- Dynamic import or online installation.
- Third-party code execution.
- Marketplace, signing, payment, and entitlement.
- Distributed plugin runtime.

These require an approved threat model, provenance policy, and sandbox.

