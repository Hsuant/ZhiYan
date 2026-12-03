# Prompt Management

Prompt definitions live in `zhiyan/modules/ai/prompts.py`.

Each prompt has:

- Capability and unique prompt ID.
- Semantic version.
- Bounded instruction text.
- Expected output model name.
- Update timestamp.

Current prompts:

| Prompt ID | Version | Output |
| --- | --- | --- |
| `goal_analysis` | 1.0.0 | `GoalAnalysisResult` |
| `learning_path_generation` | 1.0.0 | `PathDraftResult` |
| `task_assistance` | 1.0.0 | `TaskAssistanceResult` |
| `assessment_feedback` | 1.0.0 | `AssessmentFeedbackResult` |

Execution records preserve prompt ID and version so historical outputs remain
explainable after prompt updates. Prompt text is not stored in normal execution
records.

