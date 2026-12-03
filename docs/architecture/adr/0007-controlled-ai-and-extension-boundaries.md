# ADR-0007: Controlled AI and Static Extension Boundaries

## Status

Accepted for Phase 3.

## Context

Phase 3 requires replaceable AI capabilities and controlled extension without
allowing a model or third-party plugin to bypass domain rules, authorization, or
data ownership.

## Decision

- Place AI behind module-owned protocols and validated application services.
- Use a deterministic local provider as the operational fallback.
- Allow an OpenAI-compatible external adapter only through explicit configuration.
- Persist minimal AI execution metadata and structured output.
- Keep all AI path output as a draft; formal learning plans are changed only by
  application services and user action.
- Implement a static extension registry and manifest contract.
- Do not install, discover, or execute arbitrary third-party code online.
- Persist domain events in the same database transaction as the related learning
  mutation.

## Consequences

- Provider replacement does not change learning-domain code.
- Local development and tests require no external AI network.
- External AI quality and privacy still require separate approval.
- A full plugin marketplace or dynamic loader remains blocked until a sandbox and
  trust model are accepted.

