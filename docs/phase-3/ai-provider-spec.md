# AI Provider Specification

## Interface

Every provider implements:

- `name`
- `generate(AIProviderRequest) -> AIProviderResponse`
- `health() -> ProviderHealth`

The request includes capability, prompt ID/version, prompt text, and structured
input. The response includes a JSON object, provider/model identity, and optional
token counts.

## Error Contract

- Temporary timeout, transport, rate-limit, and server failures use
  `AITransientError`.
- Authentication, invalid request, and unsupported capability use
  `AIPermanentError`.
- Malformed JSON or schema-unusable content uses `AIInvalidResponseError`.
- Application routes map failures to safe external messages and never expose
  credentials or provider internals.

## Adding a Provider

1. Implement the `AIProvider` protocol in an adapter.
2. Translate vendor errors at the adapter boundary.
3. Register the provider in the composition root.
4. Add mock tests for success, timeout, and invalid output.
5. Document data-use, retention, and cost behavior.
6. Do not add a vendor SDK import to domain or learning services.

