# ZhiYan Data Dictionary

## users

| Field | Type | Rule |
| --- | --- | --- |
| `id` | UUID | Primary key |
| `email` | varchar(254) | Unique, normalized |
| `display_name` | varchar(80) | 1-80 chars |
| `password_hash` | text | PBKDF2 hash only |
| `is_active` | boolean | Account status |
| `created_at` | timestamptz | UTC |
| `last_login_at` | timestamptz, nullable | Updated on login |

## auth_sessions

`token_hash` is a unique SHA-256 hash. `expires_at` and `revoked_at` control
validity. Plaintext tokens are never persisted.

## learning_plans

Stores owner id, title, topic, goal statement, level, weekly minutes, target
date, preference, notes, idempotency key, status, warnings JSON, provider label,
and timestamps. The goal snapshot preserves the inputs used by the current path.

## path_versions and learning_stages

A path version has a monotonic `version_number` per plan and a change reason.
Stages store title, objective, position, and lifecycle status.

## learning_tasks

Tasks store title, description, objective, estimated minutes, completion
criteria, position, status, and start/completion timestamps.

## progress_records

Append-only records store task id, source status, target status, note, and
timestamp. Notes are private and excluded from logs.

## assessments

Stores plan, current stage, path version, `mastered|partial|not_mastered`,
evidence, and timestamp.

## adjustment_suggestions

Stores source version number, action, rationale, status
`suggested|applied|dismissed`, and application time.
