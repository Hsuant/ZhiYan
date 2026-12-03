# ZhiYan Domain Events

## Current Decision

The P0 uses synchronous application calls and database transactions. It does
not publish a domain event bus or outbox.

Business changes are recorded explicitly:

- Progress transitions are append-only `progress_records`.
- Assessments are append-only `assessments`.
- Adjustments are auditable rows with status and application time.
- Path changes create new version rows.

These records provide traceability without requiring asynchronous delivery.

## Future Events

Events such as `LearningPlanConfirmed`, `StageMastered`, or
`PathVersionCreated` may be introduced when a real consumer needs asynchronous
or temporal decoupling. Before that:

1. Define the confirmed consumer.
2. Define idempotency and ordering.
3. Define transaction and outbox requirements.
4. Add failure and retry behavior.

No Kafka, RabbitMQ, Redis, or in-process event abstraction is installed.
