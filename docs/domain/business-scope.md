# ZhiYan Phase 2 Business Scope

Status: P0 approved on 2026-12-02.

## Business Goal

Help an individual self-directed learner convert a learning goal into a
structured, executable, trackable, and verifiable path.

## Actors

| Actor | Authority |
| --- | --- |
| Anonymous visitor | Register or log in |
| Learner | Create and manage only their own plans and learning records |
| System | Generate rule-based drafts and record verified transitions |

No teacher, organization administrator, or multi-tenant role exists in P0.

## P0 Workflow

1. Register or log in.
2. Submit a goal, current level, weekly time budget, optional target date,
   preference, and notes.
3. Generate a structured draft path.
4. Review and confirm the plan.
5. Start and complete tasks with private progress notes.
6. Complete all tasks in a stage and submit an assessment.
7. Receive a rule-based adjustment suggestion.
8. Apply or dismiss the suggestion while preserving path history.

## P0 Capabilities

| ID | Priority | Capability |
| --- | --- | --- |
| P0-01 | P0 | Email registration, login, logout, session revocation |
| P0-02 | P0 | Owner-isolated learning goal and plan creation |
| P0-03 | P0 | Structured rule-based path generation with time-risk warning |
| P0-04 | P0 | Draft confirmation and plan persistence |
| P0-05 | P0 | Stage and task execution with progress notes |
| P0-06 | P0 | Stage assessment with three mastery outcomes |
| P0-07 | P0 | Versioned adjustment suggestions and history |
| P0-08 | P0 | Web workspace for the complete workflow |
| P0-09 | P0 | Account data export and deletion |

## P1 and P2

- P1: external AI provider adapter and structured-output evaluation.
- P1: email verification and notification adapter.
- P1: user editing of stage order and task estimates.
- P2: organizations, teachers, collaboration, content marketplace, complex
  assessment, resource crawling, and analytics.

## Acceptance

The P0 acceptance scenario is automated in
[test_p0_learning_loop.py](../../tests/integration/test_p0_learning_loop.py).
It uses a real file-backed database and the production application factory.
