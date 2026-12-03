from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from zhiyan.modules.learning.domain.enums import (
    AdjustmentAction,
    AdjustmentStatus,
    AssessmentResult,
    LearningLevel,
    LearningPreference,
    PlanStatus,
    StageStatus,
    TaskStatus,
)
from zhiyan.modules.learning.domain.recommendation import RecommendationStatus


class CreatePlanRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=120)
    goal_statement: str = Field(min_length=10, max_length=2000)
    current_level: LearningLevel
    weekly_minutes: int = Field(ge=30, le=10080)
    target_date: date | None = None
    preference: LearningPreference = LearningPreference.MIXED
    notes: str = Field(default="", max_length=4000)
    title: str | None = Field(default=None, max_length=160)

    @field_validator("topic", "goal_statement", "notes", "title")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None


class RenamePlanRequest(BaseModel):
    title: str = Field(min_length=1, max_length=160)

    @field_validator("title")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class CompleteTaskRequest(BaseModel):
    note: str = Field(default="", max_length=4000)
    actual_minutes: int | None = Field(default=None, ge=1, le=10080)

    @field_validator("note")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class UpdateTaskNotesRequest(BaseModel):
    notes: str = Field(default="", max_length=4000)

    @field_validator("notes")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class AdjustScheduleRequest(BaseModel):
    expected_version: int = Field(ge=1)
    weekly_minutes: int = Field(ge=30, le=10080)
    target_date: date | None = None
    reason: str = Field(min_length=1, max_length=200)
    trim_optional: bool = False

    @field_validator("reason")
    @classmethod
    def strip_reason(cls, value: str) -> str:
        return value.strip()


class AssessmentRequest(BaseModel):
    result: AssessmentResult
    evidence: str = Field(default="", max_length=4000)

    @field_validator("evidence")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class LearningGoalResponse(BaseModel):
    topic: str
    goal_statement: str
    current_level: LearningLevel
    weekly_minutes: int
    target_date: date | None
    preference: LearningPreference
    notes: str


class LearningTaskResponse(BaseModel):
    id: UUID
    title: str
    description: str
    objective: str
    estimated_minutes: int
    completion_criteria: str
    position: int
    status: TaskStatus
    started_at: datetime | None
    completed_at: datetime | None
    notes: str
    knowledge_keys: list[str]
    depends_on_task_ids: list[UUID]
    is_optional: bool


class LearningStageResponse(BaseModel):
    id: UUID
    title: str
    objective: str
    position: int
    status: StageStatus
    tasks: list[LearningTaskResponse]


class PathVersionResponse(BaseModel):
    id: UUID
    version_number: int
    change_reason: str
    estimated_minutes: int
    created_at: datetime
    stages: list[LearningStageResponse]


class PathVersionSummaryResponse(BaseModel):
    id: UUID
    version_number: int
    change_reason: str
    stage_count: int
    task_count: int
    estimated_minutes: int
    created_at: datetime


class ProgressRecordResponse(BaseModel):
    id: UUID
    task_id: UUID
    from_status: TaskStatus
    to_status: TaskStatus
    note: str
    created_at: datetime
    actual_minutes: int | None


class AssessmentResponse(BaseModel):
    id: UUID
    stage_id: UUID
    path_version_id: UUID
    result: AssessmentResult
    evidence: str
    created_at: datetime


class AdjustmentResponse(BaseModel):
    id: UUID
    assessment_id: UUID
    source_version: int
    action: AdjustmentAction
    title: str
    rationale: str
    status: AdjustmentStatus
    created_at: datetime
    applied_at: datetime | None


class PlanResponse(BaseModel):
    id: UUID
    title: str
    status: PlanStatus
    goal: LearningGoalResponse
    warnings: list[str]
    generation_provider: str
    current_path: PathVersionResponse
    version_history: list[PathVersionSummaryResponse]
    progress_records: list[ProgressRecordResponse]
    assessments: list[AssessmentResponse]
    adjustments: list[AdjustmentResponse]
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None


class PlanSummaryResponse(BaseModel):
    id: UUID
    title: str
    topic: str
    status: PlanStatus
    current_version: int
    task_count: int
    completed_task_count: int
    updated_at: datetime


class PlanListResponse(BaseModel):
    items: list[PlanSummaryResponse]
    total: int
    offset: int
    limit: int


class RecommendationResponse(BaseModel):
    id: UUID
    plan_id: UUID
    task_id: UUID
    title: str
    reason: str
    basis: list[str]
    status: RecommendationStatus
    created_at: datetime
    responded_at: datetime | None
