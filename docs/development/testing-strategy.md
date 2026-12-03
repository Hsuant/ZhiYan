# ZhiYan Testing Strategy

## Goals

- Prove that the application starts with valid settings.
- Prove that process-level contracts work without external services.
- Detect architecture violations early.
- Keep tests deterministic and repeatable.

## Test Layers

### Unit Tests

Test configuration, security primitives, error mapping, plugin contracts,
learning domain rules, state transitions, and path planning.

Must not use:

- Network.
- Database.
- Real external providers.

### Integration Tests

Test the FastAPI application through its HTTP boundary.

Process coverage:

- Application startup.
- Health endpoints.
- Error envelope.
- Request correlation header.
- OpenAPI availability based on settings.

### Architecture Tests

Inspect source imports to enforce dependency direction.

Phase 1 rule:

- `zhiyan.core` must not import `bootstrap`, `modules`, `infrastructure`,
  `plugins`, or `api`.

Implemented rules:

- No cross-module private imports.
- Domain code does not import frameworks, ORM, or infrastructure.
- Bootstrap is not imported by business modules.

### Configuration Tests

- Default local settings are valid.
- Environment overrides are applied.
- Invalid production CORS settings fail.
- Log level validation exists.

## Determinism

- Use fixed inputs and explicit settings.
- Do not depend on user machine timezone.
- Do not make paid or network calls in the default suite.
- External-provider tests, when added, must be marked and opt-in.

## Coverage Policy

Line coverage alone is not a quality goal. Critical paths require behavior
assertions:

- Startup success.
- Safe failure.
- Health semantics.
- Error contract.
- Authorization and persistence invariants.

Coverage thresholds can be added after the business codebase exists.

## Commands

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest tests\unit
.\.venv\Scripts\python.exe -m pytest tests\integration
.\.venv\Scripts\python.exe -m pytest tests\architecture
```

## Failure Policy

- A test failure must be reported as a failure.
- Do not remove valid assertions to make CI pass.
- Do not skip a deterministic local test without recording the reason.
- External-service failures must be distinguished from application defects.
