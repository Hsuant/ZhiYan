# ZhiYan Bounded Contexts

```mermaid
flowchart LR
    subgraph Identity
        User
        AuthSession
    end
    subgraph Learning
        LearningPlan
        PathVersion
        Stage
        Task
        Assessment
        AdjustmentSuggestion
    end
    AuthSession -->|authenticated owner id| LearningPlan
```

| Context | Responsibility | Owns data |
| --- | --- | --- |
| Identity | Registration, password login, opaque sessions, profile and account lifecycle | `users`, `auth_sessions` |
| Learning | Goals, structured paths, execution, progress, assessment and adjustments | learning tables |

The learner identity is referenced by owner id. Learning does not query identity
tables. API composition supplies the authenticated user id.
