# Phase 3 Security Review

## Controls Verified

- Existing password hashing and opaque session model remain unchanged.
- AI, knowledge, resource, analytics, recommendation, and assessment APIs require
  authentication.
- Resource and recommendation access is owner-scoped.
- AI idempotency and quota are owner-scoped.
- External AI receives structured task data only through explicit user action.
- AI output is schema-validated and cannot directly mutate a learning plan.
- Resource URLs reject unsafe schemes, embedded credentials, and private/local
  network targets.
- Error responses use stable safe messages.
- Domain events and AI execution records contain minimal structured payloads.

## Open Risks

- Login rate limiting is not implemented.
- CSRF relies on same-site cookies and first-party client usage; production
  threat-model approval is still required.
- No production secret manager is configured.
- External AI data-use, retention, and regional processing policy is not approved.
- PostgreSQL row-level constraints and live runtime security were not tested.
- Dependency vulnerability scanning was not run in this environment.

