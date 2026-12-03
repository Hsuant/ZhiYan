from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

from zhiyan.modules.learning.domain.enums import AssessmentResult


class DailyLearningPointResponse(BaseModel):
    day: date
    completed_tasks: int
    recorded_minutes: int


class AssessmentHistoryResponse(BaseModel):
    assessment_id: UUID
    plan_id: UUID
    plan_title: str
    stage_title: str
    result: AssessmentResult
    evidence: str
    created_at: datetime


class KnowledgeMasteryResponse(BaseModel):
    knowledge_key: str
    status: str
    result: AssessmentResult
    assessed_at: datetime


class PlanRiskResponse(BaseModel):
    plan_id: UUID
    plan_title: str
    remaining_estimated_minutes: int
    target_date: date | None
    risk: str
    explanation: str


class AnalyticsResponse(BaseModel):
    total_plans: int
    active_plans: int
    paused_plans: int
    completed_plans: int
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    task_completion_rate: int
    recorded_minutes: int
    assessment_count: int
    mastered_assessment_count: int
    daily_trend: list[DailyLearningPointResponse]
    assessment_history: list[AssessmentHistoryResponse]
    knowledge_mastery: list[KnowledgeMasteryResponse]
    plan_risks: list[PlanRiskResponse]
    feedback: list[str]
