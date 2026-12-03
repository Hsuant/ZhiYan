from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from zhiyan.infrastructure.tables import LearningResourceRow, TaskResourceRow
from zhiyan.modules.resources.domain.entities import (
    LearningResource,
    ResourceDifficulty,
    ResourceType,
    ResourceVerificationStatus,
)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class SqlAlchemyResourceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, resource: LearningResource) -> None:
        self._session.add(
            LearningResourceRow(
                id=resource.id,
                owner_user_id=resource.owner_user_id,
                title=resource.title,
                description=resource.description,
                resource_type=resource.resource_type.value,
                url=resource.url,
                source_name=resource.source_name,
                language=resource.language,
                difficulty=resource.difficulty.value,
                knowledge_keys=list(resource.knowledge_keys),
                verification_status=resource.verification_status.value,
                created_at=resource.created_at,
                updated_at=resource.updated_at,
            )
        )

    def list_for_owner(self, owner_user_id: UUID) -> list[LearningResource]:
        rows = self._session.scalars(
            select(LearningResourceRow)
            .where(LearningResourceRow.owner_user_id == owner_user_id)
            .order_by(LearningResourceRow.created_at.desc())
        ).all()
        return [self._to_domain(row) for row in rows]

    def get(self, resource_id: UUID, owner_user_id: UUID) -> LearningResource | None:
        row = self._session.scalar(
            select(LearningResourceRow).where(
                LearningResourceRow.id == resource_id,
                LearningResourceRow.owner_user_id == owner_user_id,
            )
        )
        return self._to_domain(row) if row is not None else None

    def delete(self, resource_id: UUID, owner_user_id: UUID) -> None:
        row = self._session.scalar(
            select(LearningResourceRow).where(
                LearningResourceRow.id == resource_id,
                LearningResourceRow.owner_user_id == owner_user_id,
            )
        )
        if row is not None:
            self._session.delete(row)

    def link_to_task(
        self,
        resource_id: UUID,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> None:
        existing = self._session.scalar(
            select(TaskResourceRow).where(
                TaskResourceRow.resource_id == resource_id,
                TaskResourceRow.owner_user_id == owner_user_id,
                TaskResourceRow.plan_id == plan_id,
                TaskResourceRow.task_id == task_id,
            )
        )
        if existing is None:
            self._session.add(
                TaskResourceRow(
                    id=uuid4(),
                    owner_user_id=owner_user_id,
                    plan_id=plan_id,
                    task_id=task_id,
                    resource_id=resource_id,
                )
            )

    def unlink_from_task(
        self,
        resource_id: UUID,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> None:
        self._session.execute(
            delete(TaskResourceRow).where(
                TaskResourceRow.resource_id == resource_id,
                TaskResourceRow.owner_user_id == owner_user_id,
                TaskResourceRow.plan_id == plan_id,
                TaskResourceRow.task_id == task_id,
            )
        )

    def list_for_task(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        task_id: UUID,
    ) -> list[LearningResource]:
        rows = self._session.scalars(
            select(LearningResourceRow)
            .join(TaskResourceRow, TaskResourceRow.resource_id == LearningResourceRow.id)
            .where(
                TaskResourceRow.owner_user_id == owner_user_id,
                TaskResourceRow.plan_id == plan_id,
                TaskResourceRow.task_id == task_id,
            )
            .order_by(LearningResourceRow.created_at)
        ).all()
        return [self._to_domain(row) for row in rows]

    @staticmethod
    def _to_domain(row: LearningResourceRow) -> LearningResource:
        return LearningResource(
            id=row.id,
            owner_user_id=row.owner_user_id,
            title=row.title,
            description=row.description,
            resource_type=ResourceType(row.resource_type),
            url=row.url,
            source_name=row.source_name,
            language=row.language,
            difficulty=ResourceDifficulty(row.difficulty),
            knowledge_keys=tuple(row.knowledge_keys),
            verification_status=ResourceVerificationStatus(row.verification_status),
            created_at=_as_utc(row.created_at),
            updated_at=_as_utc(row.updated_at),
        )
