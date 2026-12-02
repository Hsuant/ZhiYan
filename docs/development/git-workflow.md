# ZhiYan Git Workflow

## Repository

- Default branch: `main`.
- Feature branches use the `codex/` prefix by default.
- Do not commit, push, rewrite history, or tag unless explicitly requested.

## Commit Messages

Use Conventional Commits:

```text
<type>(<scope>): <summary>
```

Common types:

- `feat`
- `fix`
- `docs`
- `test`
- `refactor`
- `build`
- `ci`
- `chore`

Examples:

```text
feat(config): validate production CORS settings
docs(architecture): add first module decision guide
fix(health): return readiness status without external calls
```

Commit summaries are imperative, concise, and English or Chinese consistently
within a change.

## Changes

- Keep commits scoped to one coherent intent.
- Do not mix generated dependency churn with behavior changes.
- Do not commit `.env`, credentials, databases, logs, caches, or local build
  artifacts.
- Preserve user changes in a dirty worktree.
- Never use destructive history operations to solve merge conflicts.

## Pull Requests

A pull request should state:

- Problem and intent.
- Scope and explicit non-goals.
- Architecture impact.
- Verification commands and results.
- Security or data implications.
- Unresolved questions.

## Branch Protection Target

Once hosted:

- Require CI checks for formatting, linting, type checking, tests, and build.
- Require review for architecture, security, and data changes.
- Disallow force pushes to the default branch.
- Require dependency updates to pass the same checks.
