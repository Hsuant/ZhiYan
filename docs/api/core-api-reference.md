# ZhiYan Core API Reference

Base path: `/api/v1`. JSON requests use UTF-8. Every response includes
`X-Request-ID`. Errors use:

```json
{
  "error": {
    "code": "STABLE_ERROR_CODE",
    "message": "Safe external message",
    "request_id": "correlation-id"
  }
}
```

## Authentication

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/auth/register` | Register email account and create session |
| POST | `/auth/login` | Authenticate and create session |
| POST | `/auth/logout` | Revoke current session |
| GET | `/auth/me` | Read current identity |
| PATCH | `/auth/me` | Update display name |
| DELETE | `/auth/me` | Delete account and owned data |

Registration body:

```json
{
  "email": "learner@example.com",
  "display_name": "Learner",
  "password": "at-least-10-characters"
}
```

The session is returned as an opaque Bearer token and set as an `HttpOnly`,
`SameSite=Lax` cookie. Passwords and tokens are never logged.

## Learning Plans

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/learning-plans` | Create draft; requires `Idempotency-Key` |
| GET | `/learning-plans?offset=0&limit=20` | Owner-scoped paginated list |
| GET | `/learning-plans/export` | Export full owner learning JSON |
| GET | `/learning-plans/{id}` | Current path and history |
| PATCH | `/learning-plans/{id}` | Rename plan |
| DELETE | `/learning-plans/{id}` | Delete plan and history |
| POST | `/learning-plans/{id}/confirm` | Activate draft |
| POST | `/learning-plans/{id}/tasks/{taskId}/start` | Start task |
| POST | `/learning-plans/{id}/tasks/{taskId}/complete` | Complete task with note |
| POST | `/learning-plans/{id}/stages/{stageId}/assessments` | Record mastery |
| POST | `/learning-plans/{id}/adjustments/{adjustmentId}/apply` | Create new version |
| POST | `/learning-plans/{id}/adjustments/{adjustmentId}/dismiss` | Dismiss suggestion |

Create body:

```json
{
  "topic": "Python",
  "goal_statement": "Build a small backend project independently",
  "current_level": "beginner",
  "weekly_minutes": 480,
  "target_date": "2027-03-01",
  "preference": "practice",
  "notes": "About one hour per day",
  "title": null
}
```

Assessment body:

```json
{
  "result": "not_mastered",
  "evidence": "Functions and exception handling need review"
}
```

## Authorization and Errors

- All learning routes require a valid session.
- Plan reads and writes require the authenticated owner id.
- Cross-user access returns `404 NOT_FOUND`.
- Missing/invalid session returns `401 AUTHENTICATION_REQUIRED`.
- Invalid state transitions return `409 CONFLICT`.
- Validation returns `422 REQUEST_VALIDATION_FAILED`.
- Unexpected persistence failures roll back and return a generic `500`.

## Process Routes

- `GET /health/live`
- `GET /health/ready`
- `GET /app/` serves the Web application.
- `GET /docs` serves OpenAPI when enabled.
