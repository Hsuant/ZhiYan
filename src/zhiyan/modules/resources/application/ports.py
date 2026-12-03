from typing import Protocol
from uuid import UUID

from zhiyan.modules.resources.domain.entities import LearningResource


class ResourceRepository(Protocol):
    def add(self, resource: LearningResource) -> None: ...

    def list_for_owner(self, owner_user_id: UUID) -> list[LearningResource]: ...

    def get(self, resource_id: UUID, owner_user_id: UUID) -> LearningResource | None: ...

    def delete(self, resource_id: UUID, owner_user_id: UUID) -> None: ...

    def link_to_task(
        self,
        resource_id: UUID,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> None: ...

    def unlink_from_task(
        self,
        resource_id: UUID,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> None: ...

    def list_for_task(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> list[LearningResource]: ...


class ResourceUnitOfWork(Protocol):
    resources: ResourceRepository

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
