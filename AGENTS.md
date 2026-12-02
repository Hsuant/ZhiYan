# ZhiYan Engineering Instructions

These instructions apply to the whole repository.

## Product Independence

- ZhiYan requirements are the only source of business behavior.
- Do not copy reference-project business models, page structures, naming, or
  implementation into ZhiYan.
- Preserve legally required third-party notices.

## Before Coding

- State assumptions when requirements are incomplete.
- Do not turn hypotheses into confirmed requirements.
- Prefer a smaller reversible design over speculative infrastructure.
- Record architectural decisions that are costly to reverse.

## Implementation

- Keep changes surgical and tied to the current task.
- Respect the module dependency rules in
  `docs/architecture/module-design.md`.
- Configuration belongs in `core/config.py`; do not hard-code secrets.
- Do not add a business module without a confirmed requirement.
- Do not add database, frontend, plugin runtime, queue, or AI integrations
  before the relevant architecture decision is accepted.
- Use structured APIs and typed models instead of ad-hoc data manipulation.

## Quality Gates

- New behavior requires tests.
- A bug fix should include a regression test when practical.
- Never weaken or delete valid checks to manufacture a passing result.
- Before completion, run the relevant subset of:
  `ruff format --check`, `ruff check`, `mypy`, `pytest`, and package build.
- Report unverified items explicitly.

## Git

- Do not commit, push, rewrite history, or create tags unless explicitly asked.
- Never commit `.env`, credentials, databases, logs, or local caches.
