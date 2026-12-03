# ZhiYan Relationship Diagrams

```mermaid
erDiagram
    users ||--o{ auth_sessions : owns
    users ||--o{ learning_plans : owns
    learning_plans ||--o{ path_versions : has
    path_versions ||--o{ learning_stages : contains
    learning_stages ||--o{ learning_tasks : contains
    learning_plans ||--o{ progress_records : records
    learning_plans ||--o{ assessments : records
    learning_plans ||--o{ adjustment_suggestions : suggests
```

All resource reads join ownership through `learning_plans.owner_user_id`.
Repository tests and API tests cover cross-user access.
