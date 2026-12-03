from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class TaskAccessContext:
    plan_id: UUID
    task_id: UUID
    owner_user_id: UUID
    plan_title: str
    task_title: str
    objective: str
    description: str


class LearningTaskAccess(Protocol):
    def get_task_context(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> TaskAccessContext | None: ...
