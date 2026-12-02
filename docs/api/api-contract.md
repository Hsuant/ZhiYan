# ZhiYan API Contract

Status: Phase 1 process-level API only.

## Base Conventions

- JSON request and response bodies.
- UTF-8 encoding.
- UTC timestamps when timestamps are introduced.
- Stable machine-readable error codes.
- `X-Request-ID` on every response.

## Health Endpoints

### GET `/health/live`

Indicates that the process is running.

Example:

```json
{
  "status": "ok",
  "service": "ZhiYan API",
  "version": "0.1.0"
}
```

### GET `/health/ready`

Indicates whether the service can accept traffic. Phase 1 has no external
readiness dependency.

Example:

```json
{
  "status": "ready",
  "checks": {}
}
```

## Error Envelope

```json
{
  "error": {
    "code": "HTTP_ERROR_CODE",
    "message": "Safe external message",
    "request_id": "correlation-id"
  }
}
```

Validation details may be returned in a safe structured form, but internal
exception text, stack traces, SQL, credentials, and secret values must not be
returned.

## Versioning

Business APIs are not defined in Phase 1. Before external clients depend on a
business API, it must have an explicit versioning strategy and compatibility
policy.
