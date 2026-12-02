# ZhiYan Coding Standards

## Language and Style

- Target Python 3.11.
- Use four-space indentation.
- Use UTF-8 source files and LF line endings.
- Keep lines readable; the formatter is authoritative.
- Prefer explicit type annotations on public functions and methods.
- Use `snake_case` for functions, variables, and modules.
- Use `PascalCase` for classes and type aliases.
- Use `UPPER_SNAKE_CASE` for constants.

## Function and Class Design

- A function should perform one coherent operation.
- Prefer small functions with explicit inputs and outputs.
- Avoid boolean parameter clusters that obscure intent.
- Use classes when identity, state, or a stable set of operations matters.
- Do not create classes merely to wrap one stateless function.
- Avoid inheritance unless substitutability is real; prefer composition.

## Imports and Dependencies

- Respect the dependency direction in
  `docs/architecture/module-design.md`.
- Import public contracts, not another module's internals.
- Add a dependency only with a concrete need.
- Provider SDKs belong in adapters, not domain or application code.
- Do not use `core` as a miscellaneous utility package.

## Types and Data

- Use Pydantic models for configuration and external transport.
- Use standard dataclasses, enums, or domain classes for internal behavior.
- Do not use `Any` to avoid designing a contract.
- Validate external input at the boundary.
- Translate provider errors into internal exceptions.
- Use timezone-aware UTC datetimes for persisted or shared timestamps.

## Comments and Documentation

- Comments explain why, constraints, or non-obvious consequences.
- Do not narrate obvious assignments or control flow.
- Public module contracts should have concise docstrings.
- Architecture-changing decisions belong in ADRs, not buried in comments.
- Keep documentation accurate when behavior changes.

## Error Handling

- Catch the narrowest useful exception.
- Do not silently convert errors into plausible data.
- Do not expose stack traces or provider messages to clients.
- Preserve diagnostic context in logs.
- Use stable error codes for externally visible failures.

## Logging

- Use the project logging configuration.
- Do not log credentials, tokens, full request bodies, or sensitive fields.
- Include request or job correlation identifiers.
- Log expected business rejections at an appropriate level.
- Log unexpected failures with exception information.

## Configuration

- Read environment-backed values through the settings model.
- Do not read environment variables throughout business code.
- Provide safe local defaults.
- Validate production-critical constraints during startup.
- Never add secret values to `.env.example`.

## Testing

- Test behavior, not implementation details.
- Use dependency injection or fakes for external systems.
- Tests must not require network access by default.
- A failing test is not made optional to obtain a green result.
- Architecture constraints should be enforced by tests when practical.

## Prohibited Patterns

- Business logic in `main.py`.
- Import-time database mutation.
- Wildcard CORS with credentials.
- Raw exception text returned to clients.
- Global mutable state for request data.
- Dynamic plugin execution without an approved trust model.
- Mock fallback presented as successful live data.
- Duplicate endpoint namespaces for the same capability.
- Generic repositories or base classes with no current behavior.
