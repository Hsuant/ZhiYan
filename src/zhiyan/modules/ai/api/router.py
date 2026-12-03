from collections.abc import Callable, Iterator
from typing import Annotated, cast

from fastapi import APIRouter, Depends, Header, Query, Request

from zhiyan.modules.ai.api.schemas import (
    AIExecutionResponse,
    AIProviderHealthResponse,
    AssessmentFeedbackResponse,
    GoalAnalysisResponse,
    PathDraftResponse,
    TaskAssistanceResponse,
)
from zhiyan.modules.ai.application.models import (
    AICapability,
    AIExecutionRecord,
    AssessmentFeedbackRequest,
    AssessmentFeedbackResult,
    GoalAnalysisRequest,
    GoalAnalysisResult,
    PathDraftRequest,
    PathDraftResult,
    TaskAssistanceRequest,
    TaskAssistanceResult,
)
from zhiyan.modules.ai.application.service import AIExecutionResult, AIService
from zhiyan.shared.api.auth_context import current_user_id

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


def get_ai_service(request: Request) -> Iterator[AIService]:
    factory = cast(
        Callable[[], Iterator[AIService]],
        request.app.state.ai_service_factory,
    )
    yield from factory()


def _execution_response(execution: AIExecutionRecord) -> AIExecutionResponse:
    return AIExecutionResponse(
        id=execution.id,
        capability=execution.capability,
        provider_name=execution.provider_name,
        model_name=execution.model_name,
        prompt_id=execution.prompt_id,
        prompt_version=execution.prompt_version,
        status=execution.status,
        latency_ms=execution.latency_ms,
        input_tokens=execution.input_tokens,
        output_tokens=execution.output_tokens,
        created_at=execution.created_at,
        completed_at=execution.completed_at,
    )


def _meta(result: AIExecutionResult) -> tuple[AIExecutionResponse, bool]:
    return _execution_response(result.execution), result.replayed


@router.post("/goals/analyze", response_model=GoalAnalysisResponse)
def analyze_goal(
    payload: GoalAnalysisRequest,
    request: Request,
    service: Annotated[AIService, Depends(get_ai_service)],
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1, max_length=128),
    ],
) -> GoalAnalysisResponse:
    result, execution = service.execute_validated(
        current_user_id(request),
        AICapability.GOAL_ANALYSIS,
        payload.model_dump(mode="json"),
        idempotency_key,
        GoalAnalysisResult,
    )
    execution_response, replayed = _meta(execution)
    return GoalAnalysisResponse(
        result=result,
        execution=execution_response,
        replayed=replayed,
    )


@router.post("/paths/draft", response_model=PathDraftResponse)
def draft_path(
    payload: PathDraftRequest,
    request: Request,
    service: Annotated[AIService, Depends(get_ai_service)],
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1, max_length=128),
    ],
) -> PathDraftResponse:
    result, execution = service.execute_validated(
        current_user_id(request),
        AICapability.PATH_DRAFT,
        payload.model_dump(mode="json"),
        idempotency_key,
        PathDraftResult,
    )
    execution_response, replayed = _meta(execution)
    return PathDraftResponse(
        result=result,
        execution=execution_response,
        replayed=replayed,
    )


@router.post("/tasks/assist", response_model=TaskAssistanceResponse)
def assist_task(
    payload: TaskAssistanceRequest,
    request: Request,
    service: Annotated[AIService, Depends(get_ai_service)],
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1, max_length=128),
    ],
) -> TaskAssistanceResponse:
    result, execution = service.execute_validated(
        current_user_id(request),
        AICapability.TASK_ASSISTANCE,
        payload.model_dump(mode="json"),
        idempotency_key,
        TaskAssistanceResult,
    )
    execution_response, replayed = _meta(execution)
    return TaskAssistanceResponse(
        result=result,
        execution=execution_response,
        replayed=replayed,
    )


@router.post("/assessments/feedback", response_model=AssessmentFeedbackResponse)
def assessment_feedback(
    payload: AssessmentFeedbackRequest,
    request: Request,
    service: Annotated[AIService, Depends(get_ai_service)],
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1, max_length=128),
    ],
) -> AssessmentFeedbackResponse:
    result, execution = service.execute_validated(
        current_user_id(request),
        AICapability.ASSESSMENT_FEEDBACK,
        payload.model_dump(mode="json"),
        idempotency_key,
        AssessmentFeedbackResult,
    )
    execution_response, replayed = _meta(execution)
    return AssessmentFeedbackResponse(
        result=result,
        execution=execution_response,
        replayed=replayed,
    )


@router.get("/executions", response_model=list[AIExecutionResponse])
def list_executions(
    request: Request,
    service: Annotated[AIService, Depends(get_ai_service)],
    limit: int = Query(default=20, ge=1, le=100),
) -> list[AIExecutionResponse]:
    return [
        _execution_response(item)
        for item in service.executions(current_user_id(request), limit=limit)
    ]


@router.get("/health", response_model=list[AIProviderHealthResponse])
def get_ai_health(
    service: Annotated[AIService, Depends(get_ai_service)],
) -> list[AIProviderHealthResponse]:
    return [
        AIProviderHealthResponse(name=name, status=status, message=message)
        for name, status, message in service.health()
    ]
