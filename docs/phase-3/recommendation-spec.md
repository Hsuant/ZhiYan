# Recommendation Specification

Recommendations are rule-based and explainable in Phase 3.

Inputs:

- Current plan status.
- First open or in-progress stage.
- Incomplete tasks and dependency completion.
- Knowledge keys.
- Latest assessment result.

Each recommendation stores:

- Target task and plan.
- Human-readable reason.
- Structured basis strings.
- Creation time and suggested/accepted/dismissed status.
- Response time.

The service replaces stale suggested recommendations when the open stage changes.
Draft, paused, completed, or awaiting-assessment states do not generate a new
executable task recommendation.

