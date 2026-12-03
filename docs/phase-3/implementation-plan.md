# ZhiYan Phase 3 Implementation Plan

## 1. Assumptions

- The existing Phase 2 implementation is the business baseline.
- No external AI credentials or approved provider policy are available.
- PostgreSQL runtime and production load testing may remain unavailable.
- Third-party dynamic plugin code loading is not approved.
- The existing no-build Web client and REST API style remain the delivery model.

## 2. Milestones

| Milestone | Deliverable | Verification |
| --- | --- | --- |
| 0 | Audit and implementation baseline | Existing quality gates pass |
| 1 | Plan lifecycle, task notes, assessment/analytics pages, unified navigation | API integration tests and browser flow |
| 2 | Provider abstraction, prompt registry, execution records, quota, fallback | Unit and integration tests without network |
| 3 | Goal analysis, path draft, task assistance, assessment feedback | Schema and DAG validation tests |
| 4 | Knowledge graph, prerequisite validation, explainable recommendations | Cycle, recommendation, and response tests |
| 5 | Measured-time analytics and learning resources | Analytics and resource authorization tests |
| 6 | Static extension registry, domain event records, security hardening | Architecture/security tests |
| 7 | Documentation, full checks, package build, completion report | All available quality gates |

## 3. Dependency Order

1. Persistence migration must precede services and API routes.
2. Domain rules must precede application services.
3. Application services must precede route and Web integration.
4. AI and resource contracts must not import another module's internals.
5. Analytics may only use persisted records with explicit measurement meaning.

## 4. Risks

- SQLite and PostgreSQL can differ in JSON, UUID, and constraint behavior.
- External AI behavior cannot be accepted without provider-policy approval.
- A full frontend rewrite would create unnecessary risk; changes stay in the
  existing HTML/CSS/JavaScript client.
- Large aggregate versions can increase query cost; this will be measured and
  documented rather than hidden.

## 5. Acceptance Rule

An item is listed as complete only when code, persistence, API/UI access, and a
relevant automated or executable check exist. Environment-limited checks remain
marked as unverified.

