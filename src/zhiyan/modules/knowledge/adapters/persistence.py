from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from zhiyan.infrastructure.tables import KnowledgeNodeRow, KnowledgeRelationRow
from zhiyan.modules.knowledge.domain.entities import (
    KnowledgeDifficulty,
    KnowledgeNode,
    KnowledgeRelation,
    KnowledgeRelationType,
)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class SqlAlchemyKnowledgeRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_for_owner(self, owner_user_id: UUID) -> list[KnowledgeNode]:
        rows = self._session.scalars(
            select(KnowledgeNodeRow)
            .where(
                or_(
                    KnowledgeNodeRow.owner_user_id == owner_user_id,
                    KnowledgeNodeRow.owner_user_id.is_(None),
                )
            )
            .order_by(KnowledgeNodeRow.topic, KnowledgeNodeRow.name)
        ).all()
        return [self._node_to_domain(row) for row in rows]

    def list_relations_for_owner(self, owner_user_id: UUID) -> list[KnowledgeRelation]:
        rows = self._session.scalars(
            select(KnowledgeRelationRow).where(
                or_(
                    KnowledgeRelationRow.owner_user_id == owner_user_id,
                    KnowledgeRelationRow.owner_user_id.is_(None),
                )
            )
        ).all()
        return [
            KnowledgeRelation(
                id=row.id,
                owner_user_id=row.owner_user_id,
                source_node_id=row.source_node_id,
                target_node_id=row.target_node_id,
                relation_type=KnowledgeRelationType(row.relation_type),
                created_at=_as_utc(row.created_at),
            )
            for row in rows
        ]

    def add_node(self, node: KnowledgeNode) -> None:
        self._session.add(
            KnowledgeNodeRow(
                id=node.id,
                owner_user_id=node.owner_user_id,
                key=node.key,
                name=node.name,
                description=node.description,
                topic=node.topic,
                difficulty=node.difficulty.value,
                objectives=list(node.objectives),
                verification_method=node.verification_method,
                source=node.source,
                version=node.version,
                created_at=node.created_at,
                updated_at=node.updated_at,
            )
        )

    def add_relation(self, relation: KnowledgeRelation) -> None:
        self._session.add(
            KnowledgeRelationRow(
                id=relation.id,
                owner_user_id=relation.owner_user_id,
                source_node_id=relation.source_node_id,
                target_node_id=relation.target_node_id,
                relation_type=relation.relation_type.value,
                created_at=relation.created_at,
            )
        )

    @staticmethod
    def _node_to_domain(row: KnowledgeNodeRow) -> KnowledgeNode:
        return KnowledgeNode(
            id=row.id,
            owner_user_id=row.owner_user_id,
            key=row.key,
            name=row.name,
            description=row.description,
            topic=row.topic,
            difficulty=KnowledgeDifficulty(row.difficulty),
            objectives=tuple(row.objectives),
            verification_method=row.verification_method,
            source=row.source,
            version=row.version,
            created_at=_as_utc(row.created_at),
            updated_at=_as_utc(row.updated_at),
        )
