# ZhiYan Module Communication

## Dependency Direction

```text
bootstrap -> module API factories and application services
module API -> module application
module application -> module domain + module ports
module adapters -> module ports + shared persistence infrastructure
domain -> standard library
```

## Current Modules

| Module | Public use | Owns |
| --- | --- | --- |
| Identity | Register, login, authenticate, revoke, profile, delete | Users and sessions |
| Learning | Create, confirm, execute, assess, adjust, export | Plans and all learning history |

Authentication is resolved in the composition-root middleware. Routers read
only the authenticated user id from request state.

Learning never queries identity tables. Identity never queries learning tables.
Account deletion relies on the ownership foreign-key cascade.

## Cross-Module Rules

- No module imports another module's domain, application, or adapter internals.
- Shared infrastructure contains persistence and web infrastructure only.
- Cross-module orchestration belongs to bootstrap or process-level API
  composition.
- Application service transactions modify one plan aggregate.

Architecture tests enforce domain isolation and forbidden cross-module imports.
