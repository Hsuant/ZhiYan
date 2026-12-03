from collections.abc import Callable, Iterator
from typing import Annotated, cast

from fastapi import APIRouter, Depends, Query, Request

from zhiyan.modules.learning.api.analytics_schemas import (
    AnalyticsResponse,
    AssessmentHistoryResponse,
    DailyLearningPointResponse,
    KnowledgeMasteryResponse,
    PlanRiskResponse,
)
from zhiyan.modules.learning.application.analytics import LearningAnalyticsService
from zhiyan.shared.api.auth_context import current_user_id

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


def get_analytics_service(request: Request) -> Iterator[LearningAnalyticsService]:
    factory = cast(
        Callable[[], Iterator[LearningAnalyticsService]],
        request.app.state.analytics_service_factory,
    )
    yield from factory()


@router.get("", response_model=AnalyticsResponse)
def get_analytics(
    request: Request,
    service: Annotated[LearningAnalyticsService, Depends(get_analytics_service)],
    days: int = Query(default=14, ge=1, le=90),
) -> AnalyticsResponse:
    snapshot = service.build(current_user_id(request), days=days)
    return AnalyticsResponse(
        total_plans=snapshot.total_plans,
        active_plans=snapshot.active_plans,
        paused_plans=snapshot.paused_plans,
        completed_plans=snapshot.completed_plans,
        total_tasks=snapshot.total_tasks,
        completed_tasks=snapshot.completed_tasks,
        in_progress_tasks=snapshot.in_progress_tasks,
        task_completion_rate=snapshot.task_completion_rate,
        recorded_minutes=snapshot.recorded_minutes,
        assessment_count=snapshot.assessment_count,
        mastered_assessment_count=snapshot.mastered_assessment_count,
        daily_trend=[
            DailyLearningPointResponse(
                day=item.day,
                completed_tasks=item.completed_tasks,
                recorded_minutes=item.recorded_minutes,
            )
            for item in snapshot.daily_trend
        ],
        assessment_history=[
            AssessmentHistoryResponse(
                assessment_id=item.assessment_id,
                plan_id=item.plan_id,
                plan_title=item.plan_title,
                stage_title=item.stage_title,
                result=item.result,
                evidence=item.evidence,
                created_at=item.created_at,
            )
            for item in snapshot.assessment_history
        ],
        knowledge_mastery=[
            KnowledgeMasteryResponse(
                knowledge_key=item.knowledge_key,
                status=item.status,
                result=item.result,
                assessed_at=item.assessed_at,
            )
            for item in snapshot.knowledge_mastery
        ],
        plan_risks=[
            PlanRiskResponse(
                plan_id=item.plan_id,
                plan_title=item.plan_title,
                remaining_estimated_minutes=item.remaining_estimated_minutes,
                target_date=item.target_date,
                risk=item.risk,
                explanation=item.explanation,
            )
            for item in snapshot.plan_risks
        ],
        feedback=snapshot.feedback,
    )


@router.get("/assessments", response_model=list[AssessmentHistoryResponse])
def list_assessments(
    request: Request,
    service: Annotated[LearningAnalyticsService, Depends(get_analytics_service)],
) -> list[AssessmentHistoryResponse]:
    snapshot = service.build(current_user_id(request), days=1)
    return [
        AssessmentHistoryResponse(
            assessment_id=item.assessment_id,
            plan_id=item.plan_id,
            plan_title=item.plan_title,
            stage_title=item.stage_title,
            result=item.result,
            evidence=item.evidence,
            created_at=item.created_at,
        )
        for item in snapshot.assessment_history
    ]
