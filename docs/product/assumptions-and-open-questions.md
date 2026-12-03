# Assumptions and Open Questions

## Resolved Product Decisions

- Primary user: individual self-directed learners.
- First value: goal to structured, executable verification loop.
- Product surface: Web plus REST API.
- Identity: email account, Learner role, resource ownership.
- Production store: PostgreSQL.
- AI: optional provider, rule fallback required.

## Current Assumptions

- Simplified Chinese is the initial interface language.
- A deterministic template is acceptable for the first path draft.
- File-backed SQLite is sufficient for local automated persistence tests.
- Email verification is not required to complete the P0 acceptance scenario.
- The first learner may execute multiple tasks in a stage in any order.

## Remaining Decisions

| ID | Question | Impact |
| --- | --- | --- |
| OQ-201 | Which AI provider and data-processing agreement will be approved? | Provider adapter, privacy, cost |
| OQ-202 | Which email service and verification policy will be selected? | Account activation and notifications |
| OQ-203 | Which deployment region and secret manager apply? | Compliance and operations |
| OQ-204 | What exact backup/RPO/RTO target is required? | Persistence operations |
| OQ-205 | Should learners reorder stages and edit estimates in P1? | Plan editing model |
| OQ-206 | What export and deletion SLA applies to backups? | Data lifecycle |
| OQ-207 | What commercial licensing and copyright identity are approved? | Public distribution |

None blocks the local P0 implementation.
