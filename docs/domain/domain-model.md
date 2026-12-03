# ZhiYan Domain Model

## Identity

- `User`: account identity, normalized email, password hash, active state.
- `AuthSession`: revocable opaque token hash and expiry.

## Learning Aggregate

`LearningPlan` is the aggregate root. It owns:

- One `LearningGoal` value object.
- One or more `PathVersion` snapshots.
- `Stage` and `Task` entities inside versions.
- Append-only `ProgressRecord` entries.
- `Assessment` records.
- `AdjustmentSuggestion` records.

Current-version tasks are the only tasks that accept execution. Applying an
adjustment creates a new version and retains earlier versions.

## State Machines

### Plan

```text
draft -> active -> completed
active -> archived
```

### Stage

```text
locked -> available -> in_progress -> awaiting_assessment -> completed
```

Not-mastered assessment leaves the stage at `awaiting_assessment` until a
review version adds a task.

### Task

```text
not_started -> in_progress -> completed
```

## Invariants

- Owner identity is required for every plan read and write.
- A task starts only once and completes only after starting.
- An assessment requires all current-stage tasks completed.
- Applied adjustments preserve old versions.
- Historical path versions are never mutated by application services.
