# ZhiYan Business Rules

## Identity Rules

| ID | Rule |
| --- | --- |
| ID-01 | Email is trimmed, lowercased, valid, and unique. |
| ID-02 | Passwords are at least 10 characters and never stored in plaintext. |
| ID-03 | A revoked, expired, inactive-user, or unknown token is unauthenticated. |
| ID-04 | Logout revokes the current server-side session. |
| ID-05 | Account deletion removes the account and owner-owned learning data. |

## Learning Goal Rules

| ID | Rule |
| --- | --- |
| LG-01 | Topic length is 2-120 characters. |
| LG-02 | Goal statement is 10-2000 characters. |
| LG-03 | Weekly learning time is 30-10080 minutes. |
| LG-04 | Target date cannot be earlier than today. |
| LG-05 | Notes are limited to 4000 characters and excluded from request logs. |

## Plan Rules

| ID | Rule |
| --- | --- |
| LP-01 | A plan has one owner and a unique owner-scoped idempotency key. |
| LP-02 | A generated plan starts as draft and has at least one non-empty stage. |
| LP-03 | Confirmation activates the plan and unlocks the first stage. |
| LP-04 | Only active plans accept task execution. |
| LP-05 | Other users' plans are returned as not found. |

## Task and Assessment Rules

| ID | Rule |
| --- | --- |
| LT-01 | A task must be started before it can be completed. |
| LT-02 | Every start and completion appends a progress record. |
| LT-03 | A stage awaiting assessment cannot accept more task work. |
| LT-04 | Assessment requires all tasks in the current stage to be completed. |
| LT-05 | Mastered or partially mastered stages unlock the next stage. |
| LT-06 | Not-mastered results retain the stage for remediation. |

## Adjustment Rules

| ID | Rule |
| --- | --- |
| LA-01 | Every assessment produces one adjustment suggestion. |
| LA-02 | Applying an adjustment creates a new version and preserves all old versions. |
| LA-03 | Remediation inserts an explicit task rather than hiding a lost gap. |
| LA-04 | Applied or dismissed suggestions cannot be processed again. |
