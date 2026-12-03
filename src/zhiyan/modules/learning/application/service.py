from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import TypeVar
from uuid import UUID, uuid4

from zhiyan.core.errors import ConflictError, NotFoundError
from zhiyan.core.events import DomainEvent
from zhiyan.modules.learning.application.ports import LearningUnitOfWork, PlanPage
from zhiyan.modules.learning.domain.entities import (
    AdjustmentSuggestion,
    Assessment,
    LearningDomainError,
    LearningGoal,
    LearningPlan,
    PathVersion,
    ProgressRecord,
)
from zhiyan.modules.learning.domain.enums import (
    AssessmentResult,
    LearningLevel,
    LearningPreference,
)
from zhiyan.modules.learning.domain.planner import PathPlanner
from zhiyan.modules.learning.domain.recommendation import (
    LearningRecommendation,
    RecommendationStatus,
    build_task_recommendations,
)


@dataclass(frozen=True)
class CreatePlanResult:
    plan: LearningPlan
    replayed: bool


@dataclass(frozen=True)
class CreatePlanCommand:
    topic: str
    goal_statement: str
    current_level: LearningLevel
    weekly_minutes: int
    target_date: date | None
    preference: LearningPreference
    notes: str
    title: str | None
    idempotency_key: str


_T = TypeVar("_T")


class LearningService:
    def __init__(self, uow: LearningUnitOfWork, planner: PathPlanner) -> None:
        self._uow = uow
        self._planner = planner

    def create_plan(self, owner_user_id: UUID, command: CreatePlanCommand) -> CreatePlanResult:
        existing = self._uow.plans.get_by_idempotency(
            owner_user_id,
            command.idempotency_key,
        )
        if existing is not None:
            return CreatePlanResult(plan=existing, replayed=True)

        if command.target_date is not None and command.target_date < date.today():
            raise ConflictError("目标完成日期不能早于今天")

        try:
            goal = LearningGoal(
                topic=command.topic,
                goal_statement=command.goal_statement,
                current_level=command.current_level,
                weekly_minutes=command.weekly_minutes,
                target_date=command.target_date,
                preference=command.preference,
                notes=command.notes,
            )
        except LearningDomainError as exc:
            raise ConflictError(str(exc)) from exc

        generated = self._planner.generate(goal)
        now = datetime.now(tz=UTC)
        title = (
            command.title.strip()
            if command.title and command.title.strip()
            else f"{goal.topic}学习路径"
        )
        try:
            plan = LearningPlan.create_draft(
                plan_id=uuid4(),
                owner_user_id=owner_user_id,
                title=title,
                goal=goal,
                idempotency_key=command.idempotency_key,
                version=generated.version,
                warnings=generated.warnings,
                generation_provider=generated.provider,
                now=now,
            )
        except LearningDomainError as exc:
            raise ConflictError(str(exc)) from exc
        self._uow.plans.add(plan)
        self._record_event(plan, "LearningGoalCreated", {"topic": goal.topic}, now)
        self._record_event(
            plan,
            "LearningPathGenerated",
            {"version": generated.version.version_number, "provider": generated.provider},
            now,
        )
        self._commit()
        return CreatePlanResult(plan=plan, replayed=False)

    def list_plans(
        self,
        owner_user_id: UUID,
        *,
        offset: int,
        limit: int,
    ) -> PlanPage:
        return self._uow.plans.list_for_owner(owner_user_id, offset=offset, limit=limit)

    def get_plan(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan:
        plan = self._uow.plans.get(plan_id, owner_user_id)
        if plan is None:
            raise NotFoundError("学习计划不存在")
        return plan

    def confirm_plan(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        self._domain_action(plan.confirm, datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._record_event(
            plan,
            "LearningPathConfirmed",
            {"version": plan.current_version.version_number},
            datetime.now(tz=UTC),
        )
        self._commit()
        return plan

    def rename_plan(self, plan_id: UUID, owner_user_id: UUID, title: str) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        self._domain_action(plan.rename, title, datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._commit()
        return plan

    def archive_plan(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        plan.archive(datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._commit()
        return plan

    def delete_plan(self, plan_id: UUID, owner_user_id: UUID) -> None:
        plan = self.get_plan(plan_id, owner_user_id)
        self._uow.plans.delete(plan.id, owner_user_id)
        self._commit()

    def start_task(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        task_id: UUID,
    ) -> ProgressRecord:
        plan = self.get_plan(plan_id, owner_user_id)
        record = self._domain_action(plan.start_task, task_id, datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._commit()
        return record

    def complete_task(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        task_id: UUID,
        note: str,
        actual_minutes: int | None = None,
    ) -> ProgressRecord:
        plan = self.get_plan(plan_id, owner_user_id)
        record = self._domain_action(
            plan.complete_task,
            task_id,
            note,
            datetime.now(tz=UTC),
            actual_minutes=actual_minutes,
        )
        self._uow.plans.save(plan)
        self._record_event(
            plan,
            "LearningTaskCompleted",
            {
                "task_id": str(task_id),
                "actual_minutes": actual_minutes,
            },
            datetime.now(tz=UTC),
        )
        self._commit()
        return record

    def update_task_notes(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        task_id: UUID,
        notes: str,
    ) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        self._domain_action(
            plan.update_task_notes,
            task_id,
            notes,
            datetime.now(tz=UTC),
        )
        self._uow.plans.save(plan)
        self._commit()
        return plan

    def pause_plan(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        self._domain_action(plan.pause, datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._commit()
        return plan

    def resume_plan(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        self._domain_action(plan.resume, datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._commit()
        return plan

    def adjust_schedule(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        *,
        expected_version: int,
        weekly_minutes: int,
        target_date: date | None,
        reason: str,
        trim_optional: bool,
    ) -> LearningPlan:
        if target_date is not None and target_date < date.today():
            raise ConflictError("目标完成日期不能早于今天")
        plan = self.get_plan(plan_id, owner_user_id)
        version = self._domain_action(
            plan.adjust_schedule,
            expected_version=expected_version,
            weekly_minutes=weekly_minutes,
            target_date=target_date,
            reason=reason,
            trim_optional=trim_optional,
            now=datetime.now(tz=UTC),
        )
        self._uow.plans.save(plan)
        self._record_event(
            plan,
            "LearningPathAdjusted",
            {
                "version": version.version_number,
                "source": "schedule_change",
                "trim_optional": trim_optional,
            },
            datetime.now(tz=UTC),
        )
        self._commit()
        return plan

    def assess_stage(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        stage_id: UUID,
        result: AssessmentResult,
        evidence: str,
    ) -> tuple[Assessment, AdjustmentSuggestion]:
        plan = self.get_plan(plan_id, owner_user_id)
        assessment, suggestion = self._domain_action(
            plan.assess_stage,
            stage_id=stage_id,
            result=result,
            evidence=evidence,
            now=datetime.now(tz=UTC),
        )
        self._uow.plans.save(plan)
        self._record_event(
            plan,
            "AssessmentSubmitted",
            {"stage_id": str(stage_id), "result": result.value},
            datetime.now(tz=UTC),
        )
        self._commit()
        return assessment, suggestion

    def apply_adjustment(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        adjustment_id: UUID,
    ) -> PathVersion:
        plan = self.get_plan(plan_id, owner_user_id)
        version = self._domain_action(
            plan.apply_adjustment,
            adjustment_id,
            datetime.now(tz=UTC),
        )
        self._uow.plans.save(plan)
        self._record_event(
            plan,
            "LearningPathAdjusted",
            {"version": version.version_number, "adjustment_id": str(adjustment_id)},
            datetime.now(tz=UTC),
        )
        self._commit()
        return version

    def dismiss_adjustment(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
        adjustment_id: UUID,
    ) -> LearningPlan:
        plan = self.get_plan(plan_id, owner_user_id)
        self._domain_action(plan.dismiss_adjustment, adjustment_id, datetime.now(tz=UTC))
        self._uow.plans.save(plan)
        self._commit()
        return plan

    def export_plans(self, owner_user_id: UUID) -> list[LearningPlan]:
        page = self._uow.plans.list_for_owner(owner_user_id, offset=0, limit=10_000)
        return [self.get_plan(item.id, owner_user_id) for item in page.items]

    def recommendations(
        self,
        plan_id: UUID,
        owner_user_id: UUID,
    ) -> list[LearningRecommendation]:
        plan = self.get_plan(plan_id, owner_user_id)
        existing = self._uow.recommendations.list_for_plan(owner_user_id, plan_id)
        generated = build_task_recommendations(plan)
        expected_task_ids = {item.task_id for item in generated}
        suggested = [item for item in existing if item.status is RecommendationStatus.SUGGESTED]
        if suggested and all(item.task_id in expected_task_ids for item in suggested):
            return existing
        self._uow.recommendations.replace_suggested(owner_user_id, plan_id, generated)
        self._commit()
        return self._uow.recommendations.list_for_plan(owner_user_id, plan_id)

    def respond_recommendation(
        self,
        recommendation_id: UUID,
        owner_user_id: UUID,
        *,
        accept: bool,
    ) -> LearningRecommendation:
        recommendation = self._uow.recommendations.get(recommendation_id, owner_user_id)
        if recommendation is None:
            raise NotFoundError("学习推荐不存在")
        try:
            if accept:
                recommendation.accept(datetime.now(tz=UTC))
            else:
                recommendation.dismiss(datetime.now(tz=UTC))
        except ValueError as exc:
            raise ConflictError(str(exc)) from exc
        self._uow.recommendations.save(recommendation)
        self._commit()
        return recommendation

    def _commit(self) -> None:
        try:
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise

    @staticmethod
    def _domain_action(action: Callable[..., _T], *args: object, **kwargs: object) -> _T:
        try:
            return action(*args, **kwargs)
        except LearningDomainError as exc:
            raise ConflictError(str(exc)) from exc

    def _record_event(
        self,
        plan: LearningPlan,
        event_type: str,
        payload: dict[str, object],
        occurred_at: datetime,
    ) -> None:
        self._uow.events.add(
            DomainEvent(
                id=uuid4(),
                event_type=event_type,
                occurred_at=occurred_at,
                aggregate_id=plan.id,
                owner_user_id=plan.owner_user_id,
                payload=payload,
            )
        )
