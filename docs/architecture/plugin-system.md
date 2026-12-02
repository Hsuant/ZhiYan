# ZhiYan Plugin System Contract

Status: design contract only. Dynamic plugin loading is not implemented.

## 1. Purpose

The plugin boundary is reserved for optional capabilities that can be enabled
without modifying the core application. Phase 1 defines identity, lifecycle,
health, and trust principles so that future implementation does not begin with
an unsafe ad-hoc loader.

## 2. Non-Goals

Phase 1 does not provide:

- Discovery from arbitrary directories.
- Installation from a marketplace.
- Dynamic import or execution.
- Dependency resolution.
- Sandboxing.
- Permission enforcement.
- Plugin UI.

## 3. Manifest Contract

Every future plugin must declare:

- Unique plugin ID.
- Display name.
- Version.
- Description.
- Entry point.
- Supported ZhiYan API version.
- Declared dependencies with version constraints.
- Configuration schema.
- Requested permissions.
- Health-check contract.

Plugin IDs must be namespaced, for example `com.example.capability`, and remain
stable across releases.

## 4. Lifecycle

The preferred lifecycle is:

```text
DISCOVERED -> VALIDATED -> LOADED -> INITIALIZED -> ENABLED
                                                    |
                                                    v
DISABLED -> UNLOADED
```

Failure transitions:

- `DISCOVERED -> REJECTED` for invalid or untrusted metadata.
- `VALIDATED -> FAILED` if dependency or compatibility checks fail.
- `INITIALIZED -> FAILED` if startup fails.
- `ENABLED -> FAILED` if health degradation is not recoverable.

State transitions must be explicit and observable. A failed plugin must not
leave the core application in an undefined state.

## 5. Isolation and Failure Policy

- Plugin initialization has a timeout.
- Plugin health is reported separately from core readiness.
- Plugin failure is contained by default.
- A critical plugin may affect readiness only if the operator explicitly
  configures that dependency.
- Exceptions and logs must be attributed to the plugin ID.

## 6. Security Boundary

- Third-party code is untrusted by default.
- Plugins receive explicit capabilities, not unrestricted application objects.
- Permission checks occur in the core, not only inside the plugin.
- Plugins cannot bypass domain authorization or validation.
- Dependencies must be resolvable, pinned, and checked for known
  vulnerabilities.
- Secrets are supplied through a scoped configuration interface.
- Network, filesystem, process, and model-provider access require declared
  permissions.
- Arbitrary code execution is not enabled until a sandbox or equivalent trust
  model is approved.

## 7. Configuration

- Plugin configuration is validated against the manifest schema.
- Secrets are referenced through names, not embedded in manifest files.
- Unknown configuration keys are rejected unless a migration explicitly
  permits them.
- Environment-specific configuration is supplied by the host application.

## 8. Health

A plugin health response should include:

- Status: `HEALTHY`, `DEGRADED`, or `UNHEALTHY`.
- Message with safe external text.
- Last check timestamp.
- Optional dependency details that contain no secrets.

## 9. Versioning

- Plugins declare the ZhiYan plugin API version they target.
- Breaking contract changes require a new API version.
- Compatibility checks occur before load.
- Downgrades and rollbacks must not corrupt persisted data.

## 10. Approval Gates Before Implementation

1. Confirmed plugin use case.
2. Threat model.
3. Trust and distribution model.
4. Sandbox or isolation decision.
5. Permission model.
6. Signing and provenance strategy.
7. Upgrade and rollback plan.
8. Operational support policy.

Until all gates are met, only static first-party modules are allowed.
