# ZhiYan Core Business Capabilities

## Confirmed P0

### P0-01 Identity

- Goal: only authenticated learners create and access private plans.
- Inputs: email, display name, password, session token.
- Outputs: account, opaque session, authenticated identity.
- Rules: unique normalized email, minimum password length, salted hash,
  server-side revocation, inactive accounts cannot authenticate.
- Data: users and auth sessions.

### P0-02 Plan Creation and Generation

- Goal: convert incomplete planning work into a structured executable path.
- Inputs: topic, goal statement, current level, weekly minutes, optional target
  date, preference, notes, idempotency key.
- Outputs: draft plan with stages, tasks, completion criteria, estimates, and
  warnings.
- Rules: required values, future target date, known level/preference values,
  deterministic owner-scoped idempotency.
- Data: plan, path version, stages, and tasks.

### P0-03 Execution and Assessment

- Goal: record real learning activity and verify stage mastery.
- Inputs: task id, private note, assessment result, evidence.
- Outputs: progress records, stage state, assessment, adjustment suggestion.
- Rules: only active plans execute; tasks start before completion; assessment
  requires all current stage tasks completed.

### P0-04 Versioned Adjustment

- Goal: change the next learning step without losing history.
- Inputs: suggested adjustment id.
- Outputs: new path version, remediation task when appropriate, applied
  adjustment record.
- Rules: only suggested adjustments can be applied or dismissed; prior versions
  remain immutable.

### P0-05 Account Data Control

- Goal: let learners export or delete their account data.
- Outputs: structured JSON export; cascading account deletion.
- Rules: owner only, session invalidation after deletion.
