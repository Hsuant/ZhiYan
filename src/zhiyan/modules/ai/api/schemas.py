from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from zhiyan.modules.ai.application.models import (
    AICapability,
    AIExecutionStatus,
    AssessmentFeedbackResult,
    GoalAnalysisResult,
    PathDraftResult,
    TaskAssistanceResult,
)


class AIExecutionResponse(BaseModel):
    id: UUID
    capability: AICapability
    provider_name: str
    model_name: str
    prompt_id: str
    prompt_version: str
    status: AIExecutionStatus
    latency_ms: int | None
    input_tokens: int | None
    output_tokens: int | None
    created_at: datetime
    completed_at: datetime | None


class GoalAnalysisResponse(BaseModel):
    result: GoalAnalysisResult
    execution: AIExecutionResponse
    replayed: bool


class PathDraftResponse(BaseModel):
    result: PathDraftResult
    execution: AIExecutionResponse
    replayed: bool


class TaskAssistanceResponse(BaseModel):
    result: TaskAssistanceResult
    execution: AIExecutionResponse
    replayed: bool


class AssessmentFeedbackResponse(BaseModel):
    result: AssessmentFeedbackResult
    execution: AIExecutionResponse
    replayed: bool


class AIProviderHealthResponse(BaseModel):
    name: str
    status: str
    message: str
