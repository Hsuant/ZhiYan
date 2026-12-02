# Assumptions and Open Questions

## 1. Rules

An assumption is not a requirement. Each item records its current basis,
architectural impact, blocking status for Phase 1, and a proposed confirmation
method.

## 2. Open Questions

| ID | Question | Current assumption | Basis | Architecture impact | Blocks Phase 1? | Confirmation method |
| --- | --- | --- | --- | --- | --- | --- |
| OQ-001 | What domain does ZhiYan serve? | Domain is unconfirmed; build no business modules. | Only the product name and independence constraints are supplied. | Determines modules, entities, UX, integrations, and data policy. | No, because Phase 1 is a generic application shell. | Product owner workshop with problem and user evidence. |
| OQ-002 | Who is the primary user? | Unknown. | No user research or requirements supplied. | Affects access model, workflows, performance, and interface. | No. | Define 2-3 target segments and validate their core jobs. |
| OQ-003 | What is the first end-to-end workflow? | Unknown. | No authoritative business process supplied. | Determines APIs, state transitions, persistence, and tests. | No. | Write a measurable user scenario with acceptance criteria. |
| OQ-004 | Is an API service the right first product surface? | Use an API-first shell because it is the smallest testable service foundation. | The phase requires startup, configuration, logging, errors, and optional health checks. | A frontend or desktop app could change packaging and interface strategy. | No. | Confirm first release channel and primary interaction model. |
| OQ-005 | Is persistent data required? | No data layer in Phase 1. | No domain or data model is confirmed. | Database choice, migration policy, transactions, and backup requirements are deferred. | No. | Confirm entities, volume, consistency, and retention. |
| OQ-006 | What are the first non-functional targets? | No numeric targets beyond a fast, dependency-free startup and testability. | No workload or availability target supplied. | Affects caching, queues, scaling, storage, and observability. | No. | Define expected users, requests, data volume, latency, and uptime. |
| OQ-007 | Is authentication required? | No authentication implementation in Phase 1. | No user/role model supplied. | Identity provider, session model, authorization policy, and tenancy depend on it. | No. | Confirm actors, organizations, roles, and regulated access needs. |
| OQ-008 | Is a frontend required? | No frontend in Phase 1. | No approved user journey or design system exists. | Frontend framework, API shape, localization, and deployment are deferred. | No. | Confirm first user interface and supported devices. |
| OQ-009 | Are external AI providers allowed? | No AI integration in Phase 1. | No approved use case or operating budget exists. | Requires provider abstraction, cost controls, privacy review, and evaluation. | No. | Define task value, allowed data, budget, and fallback behavior. |
| OQ-010 | What deployment target applies? | Local and CI verification only. | No production environment supplied. | Container, cloud, network, secrets, and backup choices are deferred. | No. | Confirm hosting, environment ownership, and release process. |
| OQ-011 | What data sensitivity and compliance rules apply? | No sensitive data should be collected until reviewed. | Domain is unknown. | Affects storage, logs, retention, encryption, access, and vendor use. | No. | Complete a data classification and compliance review. |
| OQ-012 | What plugin trust model is acceptable? | Define contracts only; do not load third-party code. | Dynamic code introduces major security and support risk. | Determines sandboxing, signing, permissions, packaging, and isolation. | No. | Define extension use cases and threat model. |
| OQ-013 | Which languages must the product support? | API codes are language-neutral; UI language is unconfirmed. | No market or user locale supplied. | Affects content model, translation workflow, and UI architecture. | No. | Confirm launch markets and localization requirements. |
| OQ-014 | What commercial model and licensing exceptions apply? | CC BY-NC 4.0 is selected; commercial use requires written permission. | The project owner added `LICENSE` in commit `d5d6514`. | Affects contribution policy, commercial use, and distribution. | No for engineering; yes for public release. | Confirm the commercial model and any dual-license policy. |
| OQ-015 | Are copyright and attribution identities consistent? | Unresolved because `LICENSE` names `Hsuant` as copyright holder and `ZhangYao Xiang` in the attribution clause. | The current license file contains both names. | An inconsistent notice can make public redistribution legally ambiguous. | Yes for public release only. | Project owner and legal review; use the official CC BY-NC 4.0 legal text with one confirmed identity. |

## 3. Phase 1 Assumptions

The following low-risk assumptions are accepted only for this phase:

- A single modular Python application is preferable to microservices.
- FastAPI and Pydantic are suitable for a typed HTTP foundation.
- A project-local virtual environment can use the supplied Python 3.11
  installation.
- Health endpoints can report process readiness without external dependencies.
- No database, frontend, plugin runtime, or AI provider should be installed.

Each assumption is reversible before persistent business data exists.
