# ZhiYan Core Data Model

Production database: PostgreSQL. Test database: file-backed SQLite. ORM models
are persistence types only; domain types remain framework-independent.

## Tables

| Table | Purpose | Ownership |
| --- | --- | --- |
| `users` | Account identity and password hash | Identity |
| `auth_sessions` | Revocable session token hashes and expiry | Identity |
| `learning_plans` | Plan root, goal snapshot, status, idempotency key | Learning |
| `path_versions` | Immutable path snapshots | Learning |
| `learning_stages` | Ordered stages within a version | Learning |
| `learning_tasks` | Ordered tasks with execution state | Learning |
| `progress_records` | Append-only task transition notes | Learning |
| `assessments` | Stage mastery decisions | Learning |
| `adjustment_suggestions` | Suggested/applied/dismissed next steps | Learning |

## Constraints

- UUID primary keys throughout.
- Unique normalized user email.
- Unique session token hash.
- Unique `(owner_user_id, idempotency_key)` for plans.
- Unique `(plan_id, version_number)`.
- Unique stage position within a version.
- Unique task position within a stage.
- Foreign keys cascade from user to plans and plan to learning history.
- UTC timezone-aware timestamps.

## Transactions

Application services own write transactions. Repository mapping and graph
updates occur inside one unit of work. Any failure rolls back the session.

## IDs and Retention

Externally visible IDs are UUIDs. User/account learning data remains while the
account exists and is deleted on account deletion. Audit retention is a
pre-production operational item, not implemented as a separate archive.
