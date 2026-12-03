from collections.abc import Callable, Iterator
from typing import cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response

from zhiyan.modules.learning.api.schemas import (
    AdjustmentResponse,
    AdjustScheduleRequest,
    AssessmentRequest,
    AssessmentResponse,
    CompleteTaskRequest,
    CreatePlanRequest,
    LearningGoalResponse,
    LearningStageResponse,
    LearningTaskResponse,
    PathVersionResponse,
    PathVersionSummaryResponse,
    PlanListResponse,
    PlanResponse,
    PlanSummaryResponse,
    ProgressRecordResponse,
    RecommendationResponse,
    RenamePlanRequest,
    UpdateTaskNotesRequest,
)
from zhiyan.modules.learning.application.ports import PlanPage
from zhiyan.modules.learning.application.service import (
    CreatePlanCommand,
    LearningService,
)
from zhiyan.modules.learning.domain.entities import LearningPlan
from zhiyan.shared.api.auth_context import current_user_id

router = APIRouter(prefix="/api/v1/learning-plans", tags=["learning-plans"])


def get_learning_service(request: Request) -> Iterator[LearningService]:
    factory = cast(
        Callable[[], Iterator[LearningService]],
        request.app.state.learning_service_factory,
    )
    yield from factory()


def _plan_response(plan: LearningPlan) -> PlanResponse:
    current = plan.current_version
    return PlanResponse(
        id=plan.id,
        title=plan.title,
        status=plan.status,
        goal=LearningGoalResponse(
            topic=plan.goal.topic,
            goal_statement=plan.goal.goal_statement,
            current_level=plan.goal.current_level,
            weekly_minutes=plan.goal.weekly_minutes,
            target_date=plan.goal.target_date,
            preference=plan.goal.preference,
            notes=plan.goal.notes,
        ),
        warnings=plan.warnings,
        generation_provider=plan.generation_provider,
        current_path=PathVersionResponse(
            id=current.id,
            version_number=current.version_number,
            change_reason=current.change_reason,
            estimated_minutes=current.estimated_minutes,
            created_at=current.created_at,
            stages=[
                LearningStageResponse(
                    id=stage.id,
                    title=stage.title,
                    objective=stage.objective,
                    position=stage.position,
                    status=stage.status,
                    tasks=[
                        LearningTaskResponse(
                            id=task.id,
                            title=task.title,
                            description=task.description,
                            objective=task.objective,
                            estimated_minutes=task.estimated_minutes,
                            completion_criteria=task.completion_criteria,
                            position=task.position,
                            status=task.status,
                            started_at=task.started_at,
                            completed_at=task.completed_at,
                            notes=task.notes,
                            knowledge_keys=task.knowledge_keys,
                            depends_on_task_ids=task.depends_on_task_ids,
                            is_optional=task.is_optional,
                        )
                        for task in stage.tasks
                    ],
                )
                for stage in current.stages
            ],
        ),
        version_history=[
            PathVersionSummaryResponse(
                id=version.id,
                version_number=version.version_number,
                change_reason=version.change_reason,
                stage_count=len(version.stages),
                task_count=sum(len(stage.tasks) for stage in version.stages),
                estimated_minutes=version.estimated_minutes,
                created_at=version.created_at,
            )
            for version in sorted(plan.versions, key=lambda item: item.version_number)
        ],
        progress_records=[
            ProgressRecordResponse(
                id=record.id,
                task_id=record.task_id,
                from_status=record.from_status,
                to_status=record.to_status,
                note=record.note,
                created_at=record.created_at,
                actual_minutes=record.actual_minutes,
            )
            for record in plan.progress_records
        ],
        assessments=[
            AssessmentResponse(
                id=assessment.id,
                stage_id=assessment.stage_id,
                path_version_id=assessment.path_version_id,
                result=assessment.result,
                evidence=assessment.evidence,
                created_at=assessment.created_at,
            )
            for assessment in plan.assessments
        ],
        adjustments=[
            AdjustmentResponse(
                id=suggestion.id,
                assessment_id=suggestion.assessment_id,
                source_version=suggestion.source_version,
                action=suggestion.action,
                title=suggestion.title,
                rationale=suggestion.rationale,
                status=suggestion.status,
                created_at=suggestion.created_at,
                applied_at=suggestion.applied_at,
            )
            for suggestion in plan.adjustments
        ],
        created_at=plan.created_at,
        updated_at=plan.updated_at,
        confirmed_at=plan.confirmed_at,
    )


def _plan_list_response(page: PlanPage, offset: int, limit: int) -> PlanListResponse:
    return PlanListResponse(
        items=[
            PlanSummaryResponse(
                id=item.id,
                title=item.title,
                topic=item.topic,
                status=item.status,
                current_version=item.current_version,
                task_count=item.task_count,
                completed_task_count=item.completed_task_count,
                updated_at=item.updated_at,
            )
            for item in page.items
        ],
        total=page.total,
        offset=offset,
        limit=limit,
    )


@router.post("", response_model=PlanResponse, status_code=201)
def create_plan(
    payload: CreatePlanRequest,
    response: Response,
    request: Request,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=128),
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    result = service.create_plan(
        current_user_id(request),
        CreatePlanCommand(
            topic=payload.topic,
            goal_statement=payload.goal_statement,
            current_level=payload.current_level,
            weekly_minutes=payload.weekly_minutes,
            target_date=payload.target_date,
            preference=payload.preference,
            notes=payload.notes,
            title=payload.title,
            idempotency_key=idempotency_key,
        ),
    )
    response.status_code = 200 if result.replayed else 201
    return _plan_response(result.plan)


@router.get("", response_model=PlanListResponse)
def list_plans(
    request: Request,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: LearningService = Depends(get_learning_service),
) -> PlanListResponse:
    page = service.list_plans(current_user_id(request), offset=offset, limit=limit)
    return _plan_list_response(page, offset, limit)


@router.get("/export", response_model=list[PlanResponse])
def export_plans(
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> list[PlanResponse]:
    return [_plan_response(plan) for plan in service.export_plans(current_user_id(request))]


@router.get("/{plan_id}", response_model=PlanResponse)
def get_plan(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(service.get_plan(plan_id, current_user_id(request)))


@router.patch("/{plan_id}", response_model=PlanResponse)
def rename_plan(
    plan_id: UUID,
    payload: RenamePlanRequest,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(service.rename_plan(plan_id, current_user_id(request), payload.title))


@router.post("/{plan_id}/pause", response_model=PlanResponse)
def pause_plan(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(service.pause_plan(plan_id, current_user_id(request)))


@router.post("/{plan_id}/resume", response_model=PlanResponse)
def resume_plan(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(service.resume_plan(plan_id, current_user_id(request)))


@router.post("/{plan_id}/archive", response_model=PlanResponse)
def archive_plan(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(service.archive_plan(plan_id, current_user_id(request)))


@router.post("/{plan_id}/adjustments/schedule", response_model=PlanResponse)
def adjust_schedule(
    plan_id: UUID,
    payload: AdjustScheduleRequest,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(
        service.adjust_schedule(
            plan_id,
            current_user_id(request),
            expected_version=payload.expected_version,
            weekly_minutes=payload.weekly_minutes,
            target_date=payload.target_date,
            reason=payload.reason,
            trim_optional=payload.trim_optional,
        )
    )


@router.delete("/{plan_id}", status_code=204)
def delete_plan(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> None:
    service.delete_plan(plan_id, current_user_id(request))


@router.post("/{plan_id}/confirm", response_model=PlanResponse)
def confirm_plan(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(service.confirm_plan(plan_id, current_user_id(request)))


@router.post("/{plan_id}/tasks/{task_id}/start", response_model=PlanResponse)
def start_task(
    plan_id: UUID,
    task_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    service.start_task(plan_id, current_user_id(request), task_id)
    return _plan_response(service.get_plan(plan_id, current_user_id(request)))


@router.post("/{plan_id}/tasks/{task_id}/complete", response_model=PlanResponse)
def complete_task(
    plan_id: UUID,
    task_id: UUID,
    payload: CompleteTaskRequest,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    service.complete_task(
        plan_id,
        current_user_id(request),
        task_id,
        payload.note,
        payload.actual_minutes,
    )
    return _plan_response(service.get_plan(plan_id, current_user_id(request)))


@router.patch("/{plan_id}/tasks/{task_id}/notes", response_model=PlanResponse)
def update_task_notes(
    plan_id: UUID,
    task_id: UUID,
    payload: UpdateTaskNotesRequest,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(
        service.update_task_notes(
            plan_id,
            current_user_id(request),
            task_id,
            payload.notes,
        )
    )


@router.post("/{plan_id}/stages/{stage_id}/assessments", response_model=PlanResponse)
def assess_stage(
    plan_id: UUID,
    stage_id: UUID,
    payload: AssessmentRequest,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    service.assess_stage(
        plan_id,
        current_user_id(request),
        stage_id,
        payload.result,
        payload.evidence,
    )
    return _plan_response(service.get_plan(plan_id, current_user_id(request)))


@router.post(
    "/{plan_id}/adjustments/{adjustment_id}/apply",
    response_model=PlanResponse,
)
def apply_adjustment(
    plan_id: UUID,
    adjustment_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    service.apply_adjustment(plan_id, current_user_id(request), adjustment_id)
    return _plan_response(service.get_plan(plan_id, current_user_id(request)))


@router.post(
    "/{plan_id}/adjustments/{adjustment_id}/dismiss",
    response_model=PlanResponse,
)
def dismiss_adjustment(
    plan_id: UUID,
    adjustment_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> PlanResponse:
    return _plan_response(
        service.dismiss_adjustment(plan_id, current_user_id(request), adjustment_id)
    )


@router.get("/{plan_id}/recommendations", response_model=list[RecommendationResponse])
def get_recommendations(
    plan_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> list[RecommendationResponse]:
    return [
        RecommendationResponse(
            id=item.id,
            plan_id=item.plan_id,
            task_id=item.task_id,
            title=item.title,
            reason=item.reason,
            basis=item.basis,
            status=item.status,
            created_at=item.created_at,
            responded_at=item.responded_at,
        )
        for item in service.recommendations(plan_id, current_user_id(request))
    ]


@router.post(
    "/recommendations/{recommendation_id}/accept",
    response_model=RecommendationResponse,
)
def accept_recommendation(
    recommendation_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> RecommendationResponse:
    item = service.respond_recommendation(
        recommendation_id,
        current_user_id(request),
        accept=True,
    )
    return RecommendationResponse(
        id=item.id,
        plan_id=item.plan_id,
        task_id=item.task_id,
        title=item.title,
        reason=item.reason,
        basis=item.basis,
        status=item.status,
        created_at=item.created_at,
        responded_at=item.responded_at,
    )


@router.post(
    "/recommendations/{recommendation_id}/dismiss",
    response_model=RecommendationResponse,
)
def dismiss_recommendation(
    recommendation_id: UUID,
    request: Request,
    service: LearningService = Depends(get_learning_service),
) -> RecommendationResponse:
    item = service.respond_recommendation(
        recommendation_id,
        current_user_id(request),
        accept=False,
    )
    return RecommendationResponse(
        id=item.id,
        plan_id=item.plan_id,
        task_id=item.task_id,
        title=item.title,
        reason=item.reason,
        basis=item.basis,
        status=item.status,
        created_at=item.created_at,
        responded_at=item.responded_at,
    )
