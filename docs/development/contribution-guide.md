# ZhiYan Contribution Guide

## Before Starting

1. Read `AGENTS.md`.
2. Identify the confirmed requirement being addressed.
3. Check relevant ADRs and module boundaries.
4. If the requirement is unclear, document the assumption or ask.

## Change Scope

- Make the smallest change that solves the confirmed problem.
- Do not refactor unrelated code.
- Do not add speculative abstractions.
- Do not add a business module without an approved requirement.
- Update documentation when contracts, setup, or architecture change.

## Adding a Feature

1. Link the requirement.
2. Define success criteria and failure behavior.
3. Decide whether an ADR is required.
4. Add or update tests.
5. Implement inside the owning module.
6. Run the quality checks.
7. Report verification and remaining risks.

## Adding a Dependency

Record:

- Problem it solves.
- Why existing dependencies are insufficient.
- License.
- Maintenance status.
- Version range.
- Security and deployment impact.
- Removal or replacement cost.

## Database or External Service Changes

Require:

- Architecture decision.
- Data classification.
- Migration or failure strategy.
- Credential handling.
- Local test strategy.
- Operational rollback.

## Review Checklist

- Requirement traceability is clear.
- Module boundaries are respected.
- Configuration is externalized.
- Errors are safe and observable.
- Sensitive data is not logged.
- Tests cover success and relevant failure paths.
- No unrelated files or user changes were altered.
