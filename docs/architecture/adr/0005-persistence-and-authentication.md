# ADR-0005: PostgreSQL, SQLAlchemy, Alembic, and Opaque Sessions

Status: Accepted.

Date: 2026-12-02.

## Context

The confirmed P0 requires persistent accounts, owner-isolated learning plans,
transactional writes, path versions, and migration history.

## Decision

- Use PostgreSQL as the production database.
- Use SQLAlchemy 2.x for typed persistence and transaction management.
- Use Alembic for versioned schema migrations.
- Keep domain entities independent from SQLAlchemy models.
- Use SQLite only for deterministic local infrastructure tests and documented
  development smoke tests.
- Use email plus PBKDF2-HMAC-SHA256 password hashes with per-password salt.
- Use random opaque session tokens. Store only SHA-256 token hashes.
- Support the session through an `HttpOnly`, `SameSite=Lax` cookie and a Bearer
  token for REST clients.

Application startup must not create or migrate tables. Readiness reports
`migration_required` until the expected schema exists.

## Consequences

- Production rejects a non-PostgreSQL database URL.
- Test SQLite does not prove PostgreSQL-specific behavior; PostgreSQL
  migration and integration execution remain an environment verification item.
- Session tokens can be revoked server-side without storing plaintext tokens.
- Password verification is deliberately expensive to resist offline guessing.

## Alternatives Rejected

- JWT-only sessions would make immediate revocation harder.
- ORM entities as domain models would couple business invariants to storage.
- Startup `create_all()` would hide schema changes from operations.
- A third-party identity provider adds scope not required by the first P0.
