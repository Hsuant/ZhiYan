from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from zhiyan.infrastructure.tables import LearningPlanRow, PathVersionRow, StageRow, TaskRow
from zhiyan.modules.learning.contracts import TaskAccessContext


class SqlAlchemyLearningTaskAccess:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_task_context(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> TaskAccessContext | None:
        row = self._session.execute(
            select(LearningPlanRow.title, TaskRow)
            .join(PathVersionRow, PathVersionRow.plan_id == LearningPlanRow.id)
            .join(StageRow, StageRow.path_version_id == PathVersionRow.id)
            .join(TaskRow, TaskRow.stage_id == StageRow.id)
            .where(
                LearningPlanRow.id == plan_id,
                LearningPlanRow.owner_user_id == owner_user_id,
                TaskRow.id == task_id,
            )
            .order_by(PathVersionRow.version_number.desc())
            .limit(1)
        ).first()
        if row is None:
            return None
        plan_title, task = row
        return TaskAccessContext(
            plan_id=plan_id,
            task_id=task_id,
            owner_user_id=owner_user_id,
            plan_title=str(plan_title),
            task_title=task.title,
            objective=task.objective,
            description=task.description,
        )
