# ZhiYan User Scenarios

## Primary P0 Journey

**Actor:** Learner

1. Register and sign in.
2. Create a Python learning goal with a 90-day target and weekly time budget.
3. Receive a structured draft with prerequisite-ordered stages and tasks.
4. Confirm the path.
5. Start and complete the first stage tasks, recording notes.
6. Submit a not-mastered assessment with evidence.
7. Review the suggested remediation.
8. Apply the suggestion and see a new path version with an explicit review task.
9. Refresh the page and retrieve the same persisted state.

## Supporting Scenarios

- Duplicate create request returns the same plan under the same owner and
  idempotency key.
- Invalid task transition returns a conflict without partial writes.
- Another learner cannot read or modify the plan.
- Login creates a revocable session; logout makes it unusable.
- Account export returns structured learning data.
- Account deletion removes access and owner data.

## Out of Scope

Teacher dashboards, organizations, collaboration, course marketplace, complex
exams, and live external AI calls are not part of the first journey.
