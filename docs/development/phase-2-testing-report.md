# ZhiYan Phase 2 Testing Report

Report date: 2026-12-02, Asia/Shanghai.

## Automated Tests

Latest full run: **39 passed**.

| Layer | Count | Coverage |
| --- | ---: | --- |
| Architecture | 4 | Core direction, domain isolation, cross-module private imports, branding |
| Integration | 15 | Identity, authorization, P0 loop, health, errors, docs, Web shell, migrations |
| Unit | 20 | Configuration, security, errors, logging, plugin contracts, domain, planner |

The P0 integration test uses a real file-backed SQLite database and covers:

- Registration and opaque authentication.
- Owner-scoped idempotent plan creation.
- Structured path generation.
- Draft confirmation.
- Task start and completion.
- Stage assessment.
- Versioned remediation suggestion.
- Persisted retrieval of the updated path.
- Cross-user denial and duplicate request behavior.

## Migration Check

`alembic upgrade head` and `alembic downgrade base` are tested against an empty
SQLite database. The migration creates all nine business tables and constraints.

PostgreSQL was not available on the local host and Docker was not running.
PostgreSQL-specific execution remains unverified in this environment.

## Browser Verification

The production application factory served the real Web workspace against a
file-backed database after `alembic upgrade head`.

Observed in the browser:

1. Login succeeded.
2. Python goal form created a draft path.
3. Plan confirmation activated the first stage.
4. Four tasks were started and completed.
5. Stage status changed to awaiting assessment.
6. Not-mastered assessment produced a remediation suggestion.
7. Applying the suggestion produced path version 2 with a new review task.
8. Version history displayed v1 and v2.

The redesigned UI was also verified with a real plan card and path-detail
navigation. At the available compact/tablet viewport, document width never
exceeded the viewport and browser console errors were zero.

Dynamic interaction checks also passed: the compact navigation drawer and
backdrop opened and closed correctly, dark/light themes switched and persisted,
the theme icon updated, view/card entrance effects completed, and the dashboard
metric/progress animations rendered without browser errors.

Responsive check at the in-app browser viewport was 694 x 626 px. Document width
was 678 px, so no horizontal overflow occurred. Browser console error count was
zero.

## Quality Gates

Commands:

```powershell
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest
```

Results before final rebuild:

- Format: PASS, 120 files.
- Ruff: PASS.
- mypy: PASS, 51 source files.
- pytest: PASS, 39 tests.

Final wheel:

```text
zhiyan-0.2.0-py3-none-any.whl
size=65322
sha256=396e97711cbafb46f73598a978ecfd74c8f2acd9fcd2924f5244d122ddf48836
```

PostgreSQL-dialect offline migration SQL generation also passed. This validates
dialect compilation but not a live PostgreSQL connection.

## Not Verified

- PostgreSQL integration and performance under 50 concurrent requests.
- P95 latency targets in a representative deployment.
- Hosted GitHub Actions execution.
- External AI provider adapter, timeout, retry, and structured-output tests.
- Email verification delivery.
- Backup/restore, retention automation, monitoring, and alerting.
- Production TLS, secret manager, and deployment rollback.

These are explicitly outside the locally completed P0 verification.
