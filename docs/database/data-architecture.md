# ZhiYan Data Architecture

Status: principles only. No database is selected or implemented in Phase 1.

## 1. Why No Schema Yet

No confirmed domain entities, relationships, query patterns, data volume,
retention rules, or consistency requirements exist. Creating tables now would
encode guesses as technical debt.

## 2. Domain and Persistence Separation

- Domain entities represent business identity, invariants, and behavior.
- Persistence models represent storage structure and ORM capabilities.
- API schemas represent transport and validation.
- Mapping between these models must be explicit at boundaries.

An ORM model must not silently become the domain model or public API.

## 3. Identity Strategy

When persistence is introduced:

- Every aggregate has one stable primary identity.
- Externally visible IDs use UUIDs unless a confirmed integration requires
  another format.
- Database-specific sequence IDs may be used internally only if they never
  leak into public contracts.
- Human-readable numbers, slugs, and business codes are separate fields.
- IDs are immutable.

The concrete UUID strategy and database type require an ADR with the first
persistent module.

## 4. Common Temporal Fields

Persistent entities should normally include:

- `created_at`: UTC timestamp with timezone.
- `updated_at`: UTC timestamp with timezone.
- Optional `deleted_at` for soft deletion only when a confirmed recovery or
  retention requirement exists.
- Optional `version` for optimistic concurrency when concurrent updates are
  possible.

Do not expose storage timestamps as business event times. Domain events may
need their own occurred-at timestamp.

## 5. Integrity and Validation

- Validate transport data at the API boundary.
- Enforce business invariants in the domain/application layer.
- Use database constraints for invariants the database can reliably enforce.
- Do not place all business rules in ORM validators or database triggers.
- Unique identifiers and uniqueness rules require explicit indexes.

## 6. Transactions

- Transaction boundaries belong to application use cases.
- One transaction should modify one aggregate unless a cross-aggregate
  invariant has been explicitly designed.
- External provider calls should not be held open inside a database
  transaction without a documented reason.
- Retry behavior must be idempotent and observable.

## 7. Data Access

- A module owns access to its persistent models.
- Use narrow repositories or query ports where they reduce coupling.
- Do not create a generic repository abstraction for every entity.
- Cross-module reads use a public query contract or explicit projection.
- No module directly modifies another module's tables.

## 8. Sensitive Data

- Classify data before collection.
- Minimize collected fields and retention duration.
- Store secrets in a secret manager or environment-backed secure source.
- Encrypt data in transit; encryption at rest depends on the platform and data
  classification.
- Exclude sensitive values from logs and error messages.
- Define access, export, deletion, and audit requirements before storing
  personal or regulated data.

## 9. Backup and Recovery

Backup and recovery targets are unconfirmed. Before production persistence:

- Define RPO and RTO.
- Define backup frequency and retention.
- Test restoration, not only backup creation.
- Protect backups with access control and encryption.
- Document ownership and incident procedures.

## 10. Future Migration Principles

- Schema changes use versioned migrations.
- Migration history is immutable after release.
- Production schema creation must not happen implicitly at application startup.
- Destructive changes require a multi-step compatibility plan.
- Data migrations are separate from schema migrations when rollback semantics
  differ.
- Every migration is tested against representative data.

## 11. Data Decision Triggers

Create a data architecture ADR when:

- The first aggregate is confirmed.
- A database engine is selected.
- Multi-tenancy is introduced.
- Search, analytics, or event storage is introduced.
- Personal, financial, health, or regulated data is collected.
- Data migration from an existing system is required.
