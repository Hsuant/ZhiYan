# Phase 3 Test Strategy

## Automated Layers

- Unit: plan transitions, recommendation scope, knowledge DAG, AI path DAG,
  resource URL safety, provider output validation, plugin contracts.
- Integration: identity, owner isolation, Phase 2 loop, Phase 3 notes, pause and
  resume, analytics, AI idempotency, knowledge, resources, recommendations, and
  domain event persistence.
- Architecture: dependency direction, domain framework isolation, cross-module
  private imports, and branding.
- Migration: upgrade from empty schema to head and downgrade to base.

## Browser Acceptance

The persisted browser path covered:

1. Registration.
2. AI goal analysis.
3. Plan creation and confirmation.
4. Task detail and note update.
5. Resource creation and association.
6. Task start and completion with measured minutes.
7. Stage assessment.
8. Assessment center and knowledge mastery.
9. Analytics with real measured time.
10. Knowledge graph.
11. Recommendation boundary after stage transition.

## Remaining Gaps

- Direct 390 px mobile emulation.
- Automated browser test in CI.
- PostgreSQL integration.
- External provider sandbox behavior.
- Load and security scanning.

