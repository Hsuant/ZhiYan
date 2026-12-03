from datetime import date, datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class AICapability(StrEnum):
    GOAL_ANALYSIS = "goal_analysis"
    PATH_DRAFT = "path_draft"
    TASK_ASSISTANCE = "task_assistance"
    ASSESSMENT_FEEDBACK = "assessment_feedback"


class AIExecutionStatus(StrEnum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class GoalAnalysisRequest(BaseModel):
    text: str = Field(min_length=10, max_length=4000)
    topic: str | None = Field(default=None, min_length=1, max_length=120)


class GoalAnalysisResult(BaseModel):
    topic: str | None
    goal_statement: str
    current_level: str | None
    weekly_minutes: int | None = Field(default=None, ge=30, le=10080)
    target_date: date | None
    target_period: str | None
    key_constraints: list[str]
    unknown_fields: list[str]
    questions: list[str]


class PathDraftRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=120)
    goal_statement: str = Field(min_length=10, max_length=2000)
    current_level: str = Field(min_length=1, max_length=24)
    weekly_minutes: int = Field(ge=30, le=10080)
    target_date: date | None = None


class DraftTask(BaseModel):
    key: str = Field(min_length=2, max_length=120)
    title: str = Field(min_length=2, max_length=200)
    objective: str = Field(min_length=2, max_length=1000)
    completion_criteria: str = Field(min_length=2, max_length=1000)
    estimated_minutes: int = Field(ge=5, le=10080)
    depends_on: list[str] = Field(default_factory=list)
    knowledge_keys: list[str] = Field(default_factory=list)


class DraftStage(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    objective: str = Field(min_length=2, max_length=1000)
    tasks: list[DraftTask] = Field(min_length=1)


class PathDraftResult(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    summary: str = Field(min_length=2, max_length=4000)
    warnings: list[str]
    stages: list[DraftStage] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_dependencies(self) -> "PathDraftResult":
        keys = [task.key for stage in self.stages for task in stage.tasks]
        if len(keys) != len(set(keys)):
            raise ValueError("task keys must be unique")
        known = set(keys)
        adjacency: dict[str, list[str]] = {key: [] for key in keys}
        for stage in self.stages:
            for task in stage.tasks:
                unknown = set(task.depends_on) - known
                if unknown:
                    raise ValueError(f"unknown task dependencies: {sorted(unknown)}")
                if task.key in task.depends_on:
                    raise ValueError("a task cannot depend on itself")
                adjacency[task.key].extend(task.depends_on)

        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(key: str) -> bool:
            if key in visiting:
                return True
            if key in visited:
                return False
            visiting.add(key)
            if any(visit(dependency) for dependency in adjacency[key]):
                return True
            visiting.remove(key)
            visited.add(key)
            return False

        if any(visit(key) for key in keys):
            raise ValueError("task dependencies must be acyclic")
        return self


class TaskAssistanceRequest(BaseModel):
    task_title: str = Field(min_length=1, max_length=200)
    objective: str = Field(min_length=1, max_length=2000)
    description: str = Field(default="", max_length=4000)
    focus_question: str = Field(default="", max_length=500)


class TaskAssistanceResult(BaseModel):
    key_points: list[str] = Field(min_length=1)
    explanation: str = Field(min_length=1)
    example: str = Field(min_length=1)
    self_check_questions: list[str] = Field(min_length=1)
    common_mistakes: list[str]
    practice_suggestion: str = Field(min_length=1)


class AssessmentFeedbackRequest(BaseModel):
    plan_title: str = Field(min_length=1, max_length=160)
    stage_title: str = Field(min_length=1, max_length=160)
    result: str = Field(min_length=1, max_length=24)
    evidence: str = Field(default="", max_length=4000)


class AssessmentFeedbackResult(BaseModel):
    summary: str
    weak_points: list[str]
    review_suggestions: list[str]
    next_actions: list[str]
    boundary_note: str = "该反馈仅供参考，不会直接修改正式学习路径。"


class AIExecutionRecord(BaseModel):
    id: UUID
    user_id: UUID
    capability: AICapability
    provider_name: str
    model_name: str
    prompt_id: str
    prompt_version: str
    idempotency_key: str
    request_digest: str
    input_summary: str
    result_payload: dict[str, object] | None
    status: AIExecutionStatus
    error_code: str | None
    latency_ms: int | None
    input_tokens: int | None
    output_tokens: int | None
    created_at: datetime
    completed_at: datetime | None
