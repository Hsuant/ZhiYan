# ZhiYan Migration Strategy

Status: future policy. No database or migration tool is installed in Phase 1.

## 1. Default Tooling

When SQL persistence is approved, Alembic with SQLAlchemy 2.x is the default
candidate. Selection remains conditional on the confirmed database and query
model.

## 2. Prohibited Practices

- No `create_all()` during application startup.
- No automatic table drop or recreation in production.
- No destructive migration without a reviewed backup and rollback plan.
- No editing an already released migration.
- No application rollback that assumes the database also rolls back.

## 3. Migration Lifecycle

1. Design the model and invariant change.
2. Add a schema migration.
3. Add a separate data migration when required.
4. Test upgrade from the previous released schema.
5. Test downgrade when the migration is safely reversible.
6. Test against representative data and constraints.
7. Review locking, duration, and storage impact.
8. Release through the approved deployment pipeline.

## 4. Expand and Contract

For destructive or incompatible changes:

1. Expand: add compatible columns, tables, or APIs.
2. Dual-write or backfill with idempotency.
3. Verify data and application behavior.
4. Switch reads.
5. Remove old paths in a later release.

## 5. Rollback

Every migration must document:

- Application rollback compatibility.
- Database downgrade availability.
- Backup requirement.
- Recovery steps if forward migration fails.
- Data loss risk.

## 6. Ownership

- The owning module proposes its migrations.
- Cross-module schema changes require explicit review.
- The migration runner is an operational concern, not a route handler or
  import-time side effect.
