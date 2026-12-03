# ZhiYan Security Baseline

## 1. Scope

This baseline applies from Phase 1 and expands when new modules, data stores,
interfaces, or providers are introduced.

## 2. Secrets

- Secrets are never committed to Git.
- `.env` is local only; `.env.example` contains placeholders.
- Production secrets are supplied by a secret manager or protected environment
  configuration.
- Logs, exceptions, analytics, and error responses must not contain secrets.
- Secret rotation ownership and procedure are required before production.

## 3. Environment Configuration

- Environments are separated through explicit configuration.
- Development defaults must not be accepted as production credentials.
- Production startup validates unsafe combinations.
- Debug behavior is disabled by default.
- Documentation endpoints can be disabled independently.

## 4. Input Validation

- All external input is validated at the boundary.
- Validation errors use safe structured responses.
- File upload, when introduced, requires size, type, name, content, and malware
  controls.
- SQL access, when introduced, uses parameterized queries or ORM bindings.

## 5. API Error Safety

- Unknown errors return a generic internal error.
- Stack traces, SQL statements, local paths, credentials, and provider payloads
  are not returned to clients.
- External errors have stable codes and request correlation IDs.

## 6. Authentication and Authorization

Phase 2 implements email/password authentication and opaque sessions.

- Passwords use PBKDF2-HMAC-SHA256 with per-password salt.
- Session tokens are hashed before persistence.
- Cookies are `HttpOnly`, `SameSite=Lax`, and `Secure` in production.
- Bearer tokens are supported for REST clients.
- Protected API routes require a valid non-revoked session.
- Learning repositories always require the authenticated owner id.
- Cross-user plan access returns not found.

## 7. CORS

- Default to an empty or explicit allowlist.
- Never use `*` with credentials.
- Production rejects wildcard origins.
- Allowed methods and headers are explicit when a browser client exists.

## 8. Logging and Monitoring

- Use correlation IDs.
- Redact passwords, tokens, cookies, authorization headers, and sensitive
  business fields.
- Avoid request-body logging by default.
- Security-relevant events should be auditable when the domain requires it.

## 9. Dependencies

- Add only justified dependencies.
- Review license and maintenance status.
- Maintain a direct and transitive license inventory before distribution.
- Keep version ranges bounded.
- Run dependency vulnerability checks when the production dependency set is
  known.
- Automate dependency updates through reviewed pull requests.

The current direct dependency inventory is recorded in
[dependency-licenses.md](dependency-licenses.md).

## 10. Plugins

- Third-party code is untrusted.
- Dynamic execution remains disabled until a threat model and sandbox decision
  are approved.
- Plugins receive scoped permissions.
- Core rules cannot be bypassed by a plugin.

## 11. Data Protection

- Classify data before collection.
- Minimize collection and retention.
- Encrypt in transit.
- Use platform encryption at rest when persistent storage is introduced.
- Define backup, recovery, deletion, export, and audit responsibilities.
- Do not connect development or test workloads to production data.

## 12. Deployment

- Public deployment is out of scope for Phase 1.
- Production requires TLS, secret management, least-privilege runtime identity,
  restricted network access, and monitored health.
- Debug endpoints are not exposed publicly.

## 13. Security Verification

Implemented checks:

- No `.env` is tracked.
- Wildcard CORS is rejected.
- Unknown exceptions return generic messages.
- Request IDs are returned.
- Passwords and session tokens are stored only as hashes.
- Cross-user plan access is tested.
- Malformed or revoked authentication returns a safe 401.
- Readiness checks database schema without exposing connection details.

Still required before production:

- Dependency vulnerability scanning in CI.
- Static application security testing.
- Backup restoration and incident exercises.
- Production TLS/secret manager verification.
- Retention and audit log operations.
