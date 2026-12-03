# ZhiYan Domain Overview

## Scope

The first P0 serves individual self-directed learners. It turns a learning goal
into a structured path, records execution, validates mastery, and versions
adjustments.

```mermaid
flowchart LR
    Identity -->|owns| LearningPlan
    LearningPlan --> PathVersion
    PathVersion --> Stage
    Stage --> Task
    Task --> ProgressRecord
    Stage --> Assessment
    Assessment --> AdjustmentSuggestion
    AdjustmentSuggestion -->|applying creates| PathVersion
```

## Architecture Direction

```text
bootstrap -> module API / application / adapters
module API -> module application
module application -> domain + ports
module adapters -> module ports + infrastructure
domain -> standard library only
```

## Confirmed Boundaries

- Identity owns accounts and sessions.
- Learning owns plans and all learning records.
- PostgreSQL is the production store.
- A provider port isolates future AI generation.
- No cross-module internal imports and no plugin runtime exist.
