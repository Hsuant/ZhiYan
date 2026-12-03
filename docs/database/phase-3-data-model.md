# Phase 3 Data Model Additions

Migration chain:

```text
0001_initial
0002_phase3_learning
0003_phase3_knowledge
0004_phase3_ai
0005_phase3_resources
0006_phase3_recommendations
0007_phase3_events
0008_phase3_schedule_adjustments
```

## Learning Additions

- `learning_tasks.notes`
- `learning_tasks.knowledge_keys`
- `learning_tasks.depends_on_task_ids`
- `learning_tasks.is_optional`
- `progress_records.actual_minutes`

## New Aggregates and Records

- `knowledge_nodes` and `knowledge_relations`
- `ai_execution_records`
- `learning_resources` and `task_resources`
- `learning_recommendations`
- `domain_events`

All user-owned rows use owner foreign keys with cascade deletion. Unique
constraints protect knowledge keys, relation duplicates, resource links,
recommendation identities, plan versions, and AI idempotency keys.

`actual_minutes` is nullable by design. Missing measurement must remain missing
rather than being inferred from task estimates.

