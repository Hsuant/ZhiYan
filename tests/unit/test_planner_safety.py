from datetime import date, timedelta

from zhiyan.modules.learning.domain.entities import LearningGoal
from zhiyan.modules.learning.domain.enums import LearningLevel
from zhiyan.modules.learning.domain.planner import RuleBasedPathPlanner


def test_planner_warns_when_time_budget_is_insufficient() -> None:
    goal = LearningGoal(
        topic="Python",
        goal_statement="掌握 Python 并完成后端项目",
        current_level=LearningLevel.BEGINNER,
        weekly_minutes=60,
        target_date=date.today() + timedelta(days=7),
    )

    result = RuleBasedPathPlanner().generate(goal)

    assert result.warnings
    assert "建议减少范围或增加每周投入" in result.warnings[0]
