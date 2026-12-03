from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

import pytest

from zhiyan.modules.learning.domain.entities import LearningDomainError, LearningGoal, LearningPlan
from zhiyan.modules.learning.domain.enums import (
    AdjustmentStatus,
    AssessmentResult,
    LearningLevel,
    PlanStatus,
    StageStatus,
    TaskStatus,
)
from zhiyan.modules.learning.domain.planner import RuleBasedPathPlanner
from zhiyan.modules.learning.domain.recommendation import build_task_recommendations


def make_plan() -> LearningPlan:
    goal = LearningGoal(
        topic="Python",
        goal_statement="能够独立完成一个小型后端项目",
        current_level=LearningLevel.BEGINNER,
        weekly_minutes=480,
        target_date=date.today() + timedelta(days=90),
    )
    generated = RuleBasedPathPlanner().generate(goal)
    now = datetime.now(tz=UTC)
    return LearningPlan.create_draft(
        plan_id=uuid4(),
        owner_user_id=uuid4(),
        title="Python 学习路径",
        goal=goal,
        idempotency_key="create-python-plan",
        version=generated.version,
        warnings=generated.warnings,
        generation_provider=generated.provider,
        now=now,
    )


def test_rule_planner_creates_structured_python_path() -> None:
    plan = make_plan()

    assert len(plan.current_version.stages) >= 3
    assert plan.current_version.estimated_minutes > 0
    assert any("Python" in task.title for task in plan.current_version.stages[0].tasks)


def test_plan_execution_and_non_mastered_adjustment_create_new_version() -> None:
    plan = make_plan()
    now = datetime.now(tz=UTC)
    plan.confirm(now)
    stage = plan.current_version.stages[0]

    for task in stage.tasks:
        plan.start_task(task.id, now)
        plan.complete_task(task.id, "完成练习", now)

    assert stage.status is StageStatus.AWAITING_ASSESSMENT
    _, suggestion = plan.assess_stage(
        stage_id=stage.id,
        result=AssessmentResult.NOT_MASTERED,
        evidence="函数拆分仍不熟练",
        now=now,
    )

    assert suggestion.status is AdjustmentStatus.SUGGESTED
    assert stage.status is StageStatus.AWAITING_ASSESSMENT

    new_version = plan.apply_adjustment(suggestion.id, now)

    assert new_version.version_number == 2
    assert new_version.stages[0].tasks[0].status is TaskStatus.NOT_STARTED
    assert "专项复习" in new_version.stages[0].tasks[0].title
    assert suggestion.status is AdjustmentStatus.APPLIED


def test_task_completion_requires_start() -> None:
    plan = make_plan()
    plan.confirm(datetime.now(tz=UTC))
    task = plan.current_version.stages[0].tasks[0]

    with pytest.raises(LearningDomainError, match="进行中"):
        plan.complete_task(task.id, "", datetime.now(tz=UTC))


def test_plan_starts_as_draft() -> None:
    assert make_plan().status is PlanStatus.DRAFT


def test_recommendations_only_use_open_stage_after_confirmation() -> None:
    plan = make_plan()
    assert build_task_recommendations(plan) == []

    plan.confirm(datetime.now(tz=UTC))
    recommendations = build_task_recommendations(plan)

    first_stage = plan.current_version.stages[0]
    assert recommendations
    assert all(item.task_id in {task.id for task in first_stage.tasks} for item in recommendations)


def test_schedule_adjustment_creates_version_and_rejects_stale_request() -> None:
    plan = make_plan()
    now = datetime.now(tz=UTC)
    plan.confirm(now)

    version = plan.adjust_schedule(
        expected_version=1,
        weekly_minutes=180,
        target_date=date.today() + timedelta(days=120),
        reason="每周可投入时间减少",
        trim_optional=True,
        now=now,
    )

    assert version.version_number == 2
    assert plan.current_version.id == version.id
    assert plan.goal.weekly_minutes == 180
    assert all(all(not task.is_optional for task in stage.tasks) for stage in version.stages)
    current_task_ids = {task.id for stage in version.stages for task in stage.tasks}
    assert all(
        set(task.depends_on_task_ids).issubset(current_task_ids)
        for stage in version.stages
        for task in stage.tasks
    )

    with pytest.raises(LearningDomainError, match="已更新"):
        plan.adjust_schedule(
            expected_version=1,
            weekly_minutes=240,
            target_date=None,
            reason="重复提交",
            trim_optional=False,
            now=now,
        )
