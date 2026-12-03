# Phase 3 AI Architecture

## Boundaries

AI code lives in `zhiyan.modules.ai`. Domain and learning application code do not
import provider SDKs. The learning service does not call a model directly.

```text
API route
  -> AIService
      -> Prompt registry
      -> AI Provider protocol
      -> AI execution repository
```

## Providers

- `LocalDeterministicProvider` is enabled by default and requires no network.
- `OpenAICompatibleProvider` is configuration-driven and is not enabled unless
  `ZHIYAN_AI_PROVIDER=openai_compatible` and a key are supplied.
- Provider failures are classified as permanent, transient, or invalid response.
- Transient external failures and invalid external output can fall back to the
  local provider when fallback is enabled.

## Data and Control

- Outputs are validated with Pydantic before being returned.
- Path drafts validate unique task keys and acyclic dependencies.
- AI output never writes directly into an existing learning plan.
- Execution records store capability, provider, model, prompt ID/version,
  latency, token usage when available, status, error code, and structured output.
- Input summaries are truncated; raw prompts and credentials are not persisted.

## Reliability

- Request timeout is configured.
- Retries are bounded and use short exponential backoff.
- Per-user 24-hour quota is enforced.
- Idempotency keys prevent duplicate successful execution.
- Provider health is exposed without an external network probe.

