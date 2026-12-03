from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from zhiyan.modules.learning.domain.entities import LearningPlan
from zhiyan.modules.learning.domain.enums import (
    AssessmentResult,
    PlanStatus,
    StageStatus,
    TaskStatus,
)


class RecommendationStatus(StrEnum):
    SUGGESTED = "suggested"
    ACCEPTED = "accepted"
    DISMISSED = "dismissed"


@dataclass
class LearningRecommendation:
    id: UUID
    plan_id: UUID
    owner_user_id: UUID
    task_id: UUID
    title: str
    reason: str
    basis: list[str]
    status: RecommendationStatus
    created_at: datetime
    responded_at: datetime | None = None

    def accept(self, now: datetime) -> None:
        if self.status is not RecommendationStatus.SUGGESTED:
            raise ValueError("该推荐已处理")
        self.status = RecommendationStatus.ACCEPTED
        self.responded_at = now

    def dismiss(self, now: datetime) -> None:
        if self.status is not RecommendationStatus.SUGGESTED:
            raise ValueError("该推荐已处理")
        self.status = RecommendationStatus.DISMISSED
        self.responded_at = now


def build_task_recommendations(
    plan: LearningPlan,
    now: datetime | None = None,
) -> list[LearningRecommendation]:
    created_at = now or datetime.now(tz=UTC)
    if plan.status is not PlanStatus.ACTIVE:
        return []
    open_stages = [
        stage
        for stage in sorted(plan.current_version.stages, key=lambda item: item.position)
        if stage.status in {StageStatus.AVAILABLE, StageStatus.IN_PROGRESS}
    ]
    if not open_stages:
        return []
    current_stage = open_stages[0]
    tasks = [
        (current_stage, task)
        for task in sorted(current_stage.tasks, key=lambda item: item.position)
    ]
    completed = {task.id for _, task in tasks if task.status is TaskStatus.COMPLETED}
    available = [
        (stage, task)
        for stage, task in tasks
        if task.status is not TaskStatus.COMPLETED
        and set(task.depends_on_task_ids).issubset(completed)
    ]
    recommendations: list[LearningRecommendation] = []
    latest_assessment = plan.assessments[-1] if plan.assessments else None
    for stage, task in available[:3]:
        basis = ["任务尚未完成", f"位于当前阶段“{stage.title}”"]
        if task.depends_on_task_ids:
            basis.append("全部前置任务已经完成")
        if task.knowledge_keys:
            basis.append("覆盖知识点：" + "、".join(task.knowledge_keys))
        if latest_assessment and latest_assessment.result is AssessmentResult.NOT_MASTERED:
            basis.append("最近一次阶段验证尚未掌握")
        recommendations.append(
            LearningRecommendation(
                id=uuid4(),
                plan_id=plan.id,
                owner_user_id=plan.owner_user_id,
                task_id=task.id,
                title=f"下一步：{task.title}",
                reason=(
                    f"推荐先完成“{task.title}”，因为它的前置任务已满足，"
                    "并且是当前路径中可执行的学习步骤。"
                    if task.depends_on_task_ids
                    else f"推荐从“{task.title}”开始，因为它是当前路径中可执行的下一步。"
                ),
                basis=basis,
                status=RecommendationStatus.SUGGESTED,
                created_at=created_at,
            )
        )
    return recommendations
