from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.sql import Select

from zhiyan.infrastructure.tables import (
    AdjustmentRow,
    AssessmentRow,
    LearningPlanRow,
    PathVersionRow,
    ProgressRecordRow,
    StageRow,
    TaskRow,
)
from zhiyan.modules.learning.application.ports import PlanPage, PlanSummary
from zhiyan.modules.learning.domain.entities import (
    AdjustmentSuggestion,
    Assessment,
    LearningGoal,
    LearningPlan,
    LearningStage,
    LearningTask,
    PathVersion,
    ProgressRecord,
)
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


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class SqlAlchemyLearningPlanRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan | None:
        row = self._session.scalar(
            self._load_statement().where(
                LearningPlanRow.id == plan_id,
                LearningPlanRow.owner_user_id == owner_user_id,
            )
        )
        return self._to_domain(row) if row is not None else None

    def get_by_idempotency(
        self,
        owner_user_id: UUID,
        idempotency_key: str,
    ) -> LearningPlan | None:
        row = self._session.scalar(
            self._load_statement().where(
                LearningPlanRow.owner_user_id == owner_user_id,
                LearningPlanRow.idempotency_key == idempotency_key,
            )
        )
        return self._to_domain(row) if row is not None else None

    def add(self, plan: LearningPlan) -> None:
        self._persist(plan)

    def save(self, plan: LearningPlan) -> None:
        self._persist(plan)

    def list_for_owner(
        self,
        owner_user_id: UUID,
        *,
        offset: int,
        limit: int,
    ) -> PlanPage:
        total = self._session.scalar(
            select(func.count())
            .select_from(LearningPlanRow)
            .where(LearningPlanRow.owner_user_id == owner_user_id)
        )
        rows = self._session.scalars(
            self._load_statement()
            .where(LearningPlanRow.owner_user_id == owner_user_id)
            .order_by(LearningPlanRow.updated_at.desc())
            .offset(offset)
            .limit(limit)
        ).all()
        summaries = [self._to_summary(row) for row in rows]
        return PlanPage(items=summaries, total=int(total or 0))

    def delete(self, plan_id: UUID, owner_user_id: UUID) -> None:
        row = self._session.scalar(
            select(LearningPlanRow).where(
                LearningPlanRow.id == plan_id,
                LearningPlanRow.owner_user_id == owner_user_id,
            )
        )
        if row is not None:
            self._session.delete(row)

    @staticmethod
    def _load_statement() -> Select[LearningPlanRow]:
        return select(LearningPlanRow).options(
            selectinload(LearningPlanRow.versions)
            .selectinload(PathVersionRow.stages)
            .selectinload(StageRow.tasks),
            selectinload(LearningPlanRow.progress_records),
            selectinload(LearningPlanRow.assessments),
            selectinload(LearningPlanRow.adjustments),
        )

    def _persist(self, plan: LearningPlan) -> None:
        self._session.merge(
            LearningPlanRow(
                id=plan.id,
                owner_user_id=plan.owner_user_id,
                title=plan.title,
                topic=plan.goal.topic,
                goal_statement=plan.goal.goal_statement,
                current_level=plan.goal.current_level.value,
                weekly_minutes=plan.goal.weekly_minutes,
                target_date=plan.goal.target_date,
                preference=plan.goal.preference.value,
                notes=plan.goal.notes,
                idempotency_key=plan.idempotency_key,
                status=plan.status.value,
                warnings=plan.warnings,
                generation_provider=plan.generation_provider,
                created_at=plan.created_at,
                updated_at=plan.updated_at,
                confirmed_at=plan.confirmed_at,
            )
        )
        self._session.flush()
        for version in plan.versions:
            self._session.merge(
                PathVersionRow(
                    id=version.id,
                    plan_id=plan.id,
                    version_number=version.version_number,
                    change_reason=version.change_reason,
                    created_at=version.created_at,
                )
            )
            self._session.flush()
            for stage in version.stages:
                self._session.merge(
                    StageRow(
                        id=stage.id,
                        path_version_id=version.id,
                        title=stage.title,
                        objective=stage.objective,
                        position=stage.position,
                        status=stage.status.value,
                    )
                )
                self._session.flush()
                for task in stage.tasks:
                    self._session.merge(
                        TaskRow(
                            id=task.id,
                            stage_id=stage.id,
                            title=task.title,
                            description=task.description,
                            objective=task.objective,
                            estimated_minutes=task.estimated_minutes,
                            completion_criteria=task.completion_criteria,
                            position=task.position,
                            status=task.status.value,
                            started_at=task.started_at,
                            completed_at=task.completed_at,
                            notes=task.notes,
                            knowledge_keys=list(task.knowledge_keys),
                            depends_on_task_ids=[str(item) for item in task.depends_on_task_ids],
                            is_optional=task.is_optional,
                        )
                    )
        for record in plan.progress_records:
            self._session.merge(
                ProgressRecordRow(
                    id=record.id,
                    plan_id=plan.id,
                    task_id=record.task_id,
                    from_status=record.from_status.value,
                    to_status=record.to_status.value,
                    note=record.note,
                    created_at=record.created_at,
                    actual_minutes=record.actual_minutes,
                )
            )
        for assessment in plan.assessments:
            self._session.merge(
                AssessmentRow(
                    id=assessment.id,
                    plan_id=plan.id,
                    stage_id=assessment.stage_id,
                    path_version_id=assessment.path_version_id,
                    result=assessment.result.value,
                    evidence=assessment.evidence,
                    created_at=assessment.created_at,
                )
            )
        for suggestion in plan.adjustments:
            self._session.merge(
                AdjustmentRow(
                    id=suggestion.id,
                    plan_id=plan.id,
                    assessment_id=suggestion.assessment_id,
                    source_version=suggestion.source_version,
                    action=suggestion.action.value,
                    title=suggestion.title,
                    rationale=suggestion.rationale,
                    status=suggestion.status.value,
                    created_at=suggestion.created_at,
                    applied_at=suggestion.applied_at,
                )
            )

    @staticmethod
    def _to_summary(row: LearningPlanRow) -> PlanSummary:
        current = max(row.versions, key=lambda version: version.version_number)
        tasks = [task for stage in current.stages for task in stage.tasks]
        return PlanSummary(
            id=row.id,
            title=row.title,
            topic=row.topic,
            status=PlanStatus(row.status),
            current_version=current.version_number,
            task_count=len(tasks),
            completed_task_count=sum(task.status == TaskStatus.COMPLETED.value for task in tasks),
            updated_at=_as_utc(row.updated_at),
        )

    @staticmethod
    def _to_domain(row: LearningPlanRow) -> LearningPlan:
        versions = [
            PathVersion(
                id=version.id,
                version_number=version.version_number,
                change_reason=version.change_reason,
                stages=[
                    LearningStage(
                        id=stage.id,
                        title=stage.title,
                        objective=stage.objective,
                        position=stage.position,
                        status=StageStatus(stage.status),
                        tasks=[
                            LearningTask(
                                id=task.id,
                                title=task.title,
                                description=task.description,
                                objective=task.objective,
                                estimated_minutes=task.estimated_minutes,
                                completion_criteria=task.completion_criteria,
                                position=task.position,
                                status=TaskStatus(task.status),
                                started_at=(_as_utc(task.started_at) if task.started_at else None),
                                completed_at=(
                                    _as_utc(task.completed_at) if task.completed_at else None
                                ),
                                notes=task.notes,
                                knowledge_keys=list(task.knowledge_keys),
                                depends_on_task_ids=[
                                    UUID(item) for item in task.depends_on_task_ids
                                ],
                                is_optional=task.is_optional,
                            )
                            for task in stage.tasks
                        ],
                    )
                    for stage in version.stages
                ],
                created_at=_as_utc(version.created_at),
            )
            for version in row.versions
        ]
        return LearningPlan(
            id=row.id,
            owner_user_id=row.owner_user_id,
            title=row.title,
            goal=LearningGoal(
                topic=row.topic,
                goal_statement=row.goal_statement,
                current_level=LearningLevel(row.current_level),
                weekly_minutes=row.weekly_minutes,
                target_date=row.target_date,
                preference=LearningPreference(row.preference),
                notes=row.notes,
            ),
            idempotency_key=row.idempotency_key,
            status=PlanStatus(row.status),
            versions=versions,
            progress_records=[
                ProgressRecord(
                    id=record.id,
                    task_id=record.task_id,
                    from_status=TaskStatus(record.from_status),
                    to_status=TaskStatus(record.to_status),
                    note=record.note,
                    created_at=_as_utc(record.created_at),
                    actual_minutes=record.actual_minutes,
                )
                for record in row.progress_records
            ],
            assessments=[
                Assessment(
                    id=assessment.id,
                    stage_id=assessment.stage_id,
                    path_version_id=assessment.path_version_id,
                    result=AssessmentResult(assessment.result),
                    evidence=assessment.evidence,
                    created_at=_as_utc(assessment.created_at),
                )
                for assessment in row.assessments
            ],
            adjustments=[
                AdjustmentSuggestion(
                    id=suggestion.id,
                    assessment_id=suggestion.assessment_id,
                    source_version=suggestion.source_version,
                    action=AdjustmentAction(suggestion.action),
                    title=suggestion.title,
                    rationale=suggestion.rationale,
                    status=AdjustmentStatus(suggestion.status),
                    created_at=_as_utc(suggestion.created_at),
                    applied_at=(_as_utc(suggestion.applied_at) if suggestion.applied_at else None),
                )
                for suggestion in row.adjustments
            ],
            created_at=_as_utc(row.created_at),
            updated_at=_as_utc(row.updated_at),
            confirmed_at=_as_utc(row.confirmed_at) if row.confirmed_at else None,
            warnings=list(row.warnings),
            generation_provider=row.generation_provider,
        )
