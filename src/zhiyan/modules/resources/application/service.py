from datetime import UTC, datetime
from uuid import UUID, uuid4

from zhiyan.core.errors import ConflictError, NotFoundError
from zhiyan.modules.learning.contracts import LearningTaskAccess
from zhiyan.modules.resources.application.ports import ResourceUnitOfWork
from zhiyan.modules.resources.domain.entities import (
    LearningResource,
    ResourceDifficulty,
    ResourceDomainError,
    ResourceType,
    ResourceVerificationStatus,
)


class ResourceService:
    def __init__(self, uow: ResourceUnitOfWork, task_access: LearningTaskAccess) -> None:
        self._uow = uow
        self._task_access = task_access

    def create_resource(
        self,
        owner_user_id: UUID,
        *,
        title: str,
        description: str,
        resource_type: ResourceType,
        url: str | None,
        source_name: str,
        language: str,
        difficulty: ResourceDifficulty,
        knowledge_keys: list[str],
    ) -> LearningResource:
        now = datetime.now(tz=UTC)
        try:
            resource = LearningResource(
                id=uuid4(),
                owner_user_id=owner_user_id,
                title=title.strip(),
                description=description.strip(),
                resource_type=resource_type,
                url=url.strip() if url and url.strip() else None,
                source_name=source_name.strip(),
                language=language.strip(),
                difficulty=difficulty,
                knowledge_keys=tuple(
                    dict.fromkeys(key.strip() for key in knowledge_keys if key.strip())
                ),
                verification_status=ResourceVerificationStatus.UNVERIFIED,
                created_at=now,
                updated_at=now,
            )
        except ResourceDomainError as exc:
            raise ConflictError(str(exc)) from exc
        self._uow.resources.add(resource)
        self._commit()
        return resource

    def list_resources(self, owner_user_id: UUID) -> list[LearningResource]:
        return self._uow.resources.list_for_owner(owner_user_id)

    def delete_resource(self, owner_user_id: UUID, resource_id: UUID) -> None:
        if self._uow.resources.get(resource_id, owner_user_id) is None:
            raise NotFoundError("学习资源不存在")
        self._uow.resources.delete(resource_id, owner_user_id)
        self._commit()

    def attach_to_task(
        self,
        owner_user_id: UUID,
        resource_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> None:
        if self._uow.resources.get(resource_id, owner_user_id) is None:
            raise NotFoundError("学习资源不存在")
        if self._task_access.get_task_context(owner_user_id, plan_id, task_id) is None:
            raise NotFoundError("学习任务不存在")
        self._uow.resources.link_to_task(resource_id, owner_user_id, plan_id, task_id)
        self._commit()

    def unlink_from_task(
        self,
        owner_user_id: UUID,
        resource_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> None:
        if self._task_access.get_task_context(owner_user_id, plan_id, task_id) is None:
            raise NotFoundError("学习任务不存在")
        self._uow.resources.unlink_from_task(resource_id, owner_user_id, plan_id, task_id)
        self._commit()

    def list_task_resources(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> list[LearningResource]:
        if self._task_access.get_task_context(owner_user_id, plan_id, task_id) is None:
            raise NotFoundError("学习任务不存在")
        return self._uow.resources.list_for_task(owner_user_id, plan_id, task_id)

    def _commit(self) -> None:
        try:
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise
