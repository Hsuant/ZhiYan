# P0 Learning Loop

1. Learner registers or logs in.
2. Learner submits the goal and time constraints.
3. Application validates input and obtains an owner-scoped idempotency key.
4. Rule planner creates a structured draft with stages, tasks, estimates, and
   feasibility warnings.
5. Learner confirms the draft; plan becomes active and stage one unlocks.
6. Task start and completion append progress records.
7. Completing all stage tasks changes stage to awaiting assessment.
8. Learner records mastered, partial, or not-mastered with evidence.
9. Domain creates an adjustment suggestion.
10. Learner applies or dismisses it.
11. Applying creates a new immutable path version and, where needed, an explicit
    remediation task.

## Failure Behavior

| Condition | Behavior |
| --- | --- |
| Invalid or duplicate account | Stable 409 error |
| Missing/expired session | Stable 401 error |
| Cross-user resource | 404 without existence disclosure |
| Invalid task transition | 409, no transaction commit |
| Persistence failure | Transaction rollback, generic 500 response |
| Duplicate plan request | Same owner-scoped draft returned |
| External AI unavailable | Rule planner remains operational |
