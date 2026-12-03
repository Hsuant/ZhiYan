from dataclasses import dataclass
from datetime import date, datetime, timedelta
from uuid import UUID

from zhiyan.modules.learning.application.ports import LearningUnitOfWork
from zhiyan.modules.learning.domain.entities import LearningPlan, LearningStage
from zhiyan.modules.learning.domain.enums import (
    AssessmentResult,
    PlanStatus,
    TaskStatus,
)


@dataclass(frozen=True)
class DailyLearningPoint:
    day: date
    completed_tasks: int
    recorded_minutes: int


@dataclass(frozen=True)
class AssessmentHistoryItem:
    assessment_id: UUID
    plan_id: UUID
    plan_title: str
    stage_title: str
    result: AssessmentResult
    evidence: str
    created_at: datetime


@dataclass(frozen=True)
class KnowledgeMasteryItem:
    knowledge_key: str
    status: str
    result: AssessmentResult
    assessed_at: datetime


@dataclass(frozen=True)
class PlanRiskItem:
    plan_id: UUID
    plan_title: str
    remaining_estimated_minutes: int
    target_date: date | None
    risk: str
    explanation: str


@dataclass(frozen=True)
class AnalyticsSnapshot:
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
    daily_trend: list[DailyLearningPoint]
    assessment_history: list[AssessmentHistoryItem]
    knowledge_mastery: list[KnowledgeMasteryItem]
    plan_risks: list[PlanRiskItem]
    feedback: list[str]


class LearningAnalyticsService:
    def __init__(self, uow: LearningUnitOfWork) -> None:
        self._uow = uow

    def build(self, owner_user_id: UUID, *, days: int = 14) -> AnalyticsSnapshot:
        page = self._uow.plans.list_for_owner(owner_user_id, offset=0, limit=10_000)
        plans = [self._uow.plans.get(item.id, owner_user_id) for item in page.items]
        available = [plan for plan in plans if plan is not None]
        today = date.today()
        start_day = today - timedelta(days=max(days - 1, 0))
        completed_by_day: dict[date, tuple[int, int]] = {}
        assessment_history: list[AssessmentHistoryItem] = []
        knowledge: dict[str, KnowledgeMasteryItem] = {}

        for plan in available:
            for record in plan.progress_records:
                if record.to_status is not TaskStatus.COMPLETED:
                    continue
                record_day = record.created_at.date()
                if record_day < start_day:
                    continue
                count, minutes = completed_by_day.get(record_day, (0, 0))
                completed_by_day[record_day] = (
                    count + 1,
                    minutes + (record.actual_minutes or 0),
                )
            for assessment in plan.assessments:
                stage = self._stage_for_assessment(plan, assessment.stage_id)
                if stage is None:
                    continue
                assessment_history.append(
                    AssessmentHistoryItem(
                        assessment_id=assessment.id,
                        plan_id=plan.id,
                        plan_title=plan.title,
                        stage_title=stage.title,
                        result=assessment.result,
                        evidence=assessment.evidence,
                        created_at=assessment.created_at,
                    )
                )
                keys = {key for task in stage.tasks for key in task.knowledge_keys}
                for key in keys:
                    current = knowledge.get(key)
                    if current is None or assessment.created_at >= current.assessed_at:
                        knowledge[key] = KnowledgeMasteryItem(
                            knowledge_key=key,
                            status=(
                                "mastered"
                                if assessment.result is AssessmentResult.MASTERED
                                else "needs_review"
                            ),
                            result=assessment.result,
                            assessed_at=assessment.created_at,
                        )

        tasks = [
            task
            for plan in available
            for stage in plan.current_version.stages
            for task in stage.tasks
        ]
        completed_tasks = sum(task.status is TaskStatus.COMPLETED for task in tasks)
        in_progress_tasks = sum(task.status is TaskStatus.IN_PROGRESS for task in tasks)
        recorded_minutes = sum(
            record.actual_minutes or 0 for plan in available for record in plan.progress_records
        )
        assessment_history.sort(key=lambda item: item.created_at, reverse=True)
        knowledge_items = sorted(
            knowledge.values(),
            key=lambda item: item.assessed_at,
            reverse=True,
        )
        daily_trend = [
            DailyLearningPoint(
                day=start_day + timedelta(days=offset),
                completed_tasks=completed_by_day.get(
                    start_day + timedelta(days=offset),
                    (0, 0),
                )[0],
                recorded_minutes=completed_by_day.get(
                    start_day + timedelta(days=offset),
                    (0, 0),
                )[1],
            )
            for offset in range(max(days, 0))
        ]
        plan_risks = [risk for plan in available if (risk := self._plan_risk(plan)) is not None]
        feedback = self._feedback(
            available,
            completed_tasks,
            recorded_minutes,
            knowledge_items,
            plan_risks,
        )
        return AnalyticsSnapshot(
            total_plans=len(available),
            active_plans=sum(plan.status is PlanStatus.ACTIVE for plan in available),
            paused_plans=sum(plan.status is PlanStatus.PAUSED for plan in available),
            completed_plans=sum(plan.status is PlanStatus.COMPLETED for plan in available),
            total_tasks=len(tasks),
            completed_tasks=completed_tasks,
            in_progress_tasks=in_progress_tasks,
            task_completion_rate=round(completed_tasks / len(tasks) * 100) if tasks else 0,
            recorded_minutes=recorded_minutes,
            assessment_count=len(assessment_history),
            mastered_assessment_count=sum(
                item.result is AssessmentResult.MASTERED for item in assessment_history
            ),
            daily_trend=daily_trend,
            assessment_history=assessment_history,
            knowledge_mastery=knowledge_items,
            plan_risks=plan_risks,
            feedback=feedback,
        )

    @staticmethod
    def _stage_for_assessment(plan: LearningPlan, stage_id: UUID) -> LearningStage | None:
        for version in plan.versions:
            for stage in version.stages:
                if stage.id == stage_id:
                    return stage
        return None

    @staticmethod
    def _plan_risk(plan: LearningPlan) -> PlanRiskItem | None:
        if plan.status not in {PlanStatus.ACTIVE, PlanStatus.PAUSED}:
            return None
        current_tasks = [task for stage in plan.current_version.stages for task in stage.tasks]
        if all(task.status is TaskStatus.COMPLETED for task in current_tasks):
            return None
        remaining = sum(
            task.estimated_minutes
            for task in current_tasks
            if task.status is not TaskStatus.COMPLETED
        )
        if plan.goal.target_date is None:
            return PlanRiskItem(
                plan_id=plan.id,
                plan_title=plan.title,
                remaining_estimated_minutes=remaining,
                target_date=None,
                risk="open_ended",
                explanation="计划没有目标日期，无法计算时间偏差。",
            )
        days = max((plan.goal.target_date - date.today()).days, 0)
        available = round(days / 7 * plan.goal.weekly_minutes)
        if available < remaining:
            return PlanRiskItem(
                plan_id=plan.id,
                plan_title=plan.title,
                remaining_estimated_minutes=remaining,
                target_date=plan.goal.target_date,
                risk="behind",
                explanation=(
                    f"按每周 {plan.goal.weekly_minutes} 分钟预算，剩余 "
                    f"{available} 分钟，低于任务估算的 {remaining} 分钟。"
                ),
            )
        return PlanRiskItem(
            plan_id=plan.id,
            plan_title=plan.title,
            remaining_estimated_minutes=remaining,
            target_date=plan.goal.target_date,
            risk="on_track",
            explanation="按当前每周时间预算，剩余估算仍在目标日期范围内。",
        )

    @staticmethod
    def _feedback(
        plans: list[LearningPlan],
        completed_tasks: int,
        recorded_minutes: int,
        knowledge: list[KnowledgeMasteryItem],
        risks: list[PlanRiskItem],
    ) -> list[str]:
        if not plans:
            return ["创建第一份学习计划后，这里会基于真实记录生成反馈。"]
        feedback = [f"当前共有 {len(plans)} 份学习计划，记录了 {completed_tasks} 项已完成任务。"]
        if recorded_minutes:
            feedback.append(f"已记录的实际学习投入为 {recorded_minutes} 分钟。")
        else:
            feedback.append("尚未记录实际学习时长，时间趋势不会使用估算值替代。")
        needs_review = [item for item in knowledge if item.status == "needs_review"]
        if needs_review:
            feedback.append(f"最近评估显示 {len(needs_review)} 个知识点仍需加强。")
        behind = [risk for risk in risks if risk.risk == "behind"]
        if behind:
            feedback.append(f"{len(behind)} 份计划按估算时间可能落后于目标日期。")
        return feedback
