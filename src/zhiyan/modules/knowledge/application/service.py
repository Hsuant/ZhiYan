from datetime import UTC, datetime
from uuid import UUID, uuid4

from zhiyan.core.errors import ConflictError, NotFoundError
from zhiyan.modules.knowledge.application.ports import KnowledgeUnitOfWork
from zhiyan.modules.knowledge.domain.catalog import BUILTIN_KNOWLEDGE
from zhiyan.modules.knowledge.domain.entities import (
    KnowledgeDifficulty,
    KnowledgeDomainError,
    KnowledgeGraph,
    KnowledgeNode,
    KnowledgeRelation,
    KnowledgeRelationType,
)


class KnowledgeService:
    def __init__(self, uow: KnowledgeUnitOfWork) -> None:
        self._uow = uow

    def get_graph(self, owner_user_id: UUID, *, topic: str | None = None) -> KnowledgeGraph:
        custom_nodes = self._uow.knowledge.list_for_owner(owner_user_id)
        nodes = [*BUILTIN_KNOWLEDGE.nodes, *custom_nodes]
        node_ids = {node.id for node in nodes}
        relations = [
            *BUILTIN_KNOWLEDGE.relations,
            *[
                relation
                for relation in self._uow.knowledge.list_relations_for_owner(owner_user_id)
                if relation.source_node_id in node_ids and relation.target_node_id in node_ids
            ],
        ]
        if topic:
            normalized = topic.strip().lower()
            filtered_ids = {node.id for node in nodes if normalized in node.topic.lower()}
            related_ids = {
                relation.source_node_id
                for relation in relations
                if relation.target_node_id in filtered_ids
            } | {
                relation.target_node_id
                for relation in relations
                if relation.source_node_id in filtered_ids
            }
            filtered_ids |= related_ids
            nodes = [node for node in nodes if node.id in filtered_ids]
            relations = [
                relation
                for relation in relations
                if relation.source_node_id in filtered_ids
                and relation.target_node_id in filtered_ids
            ]
        return KnowledgeGraph(nodes=nodes, relations=relations)

    def create_node(
        self,
        owner_user_id: UUID,
        *,
        key: str,
        name: str,
        description: str,
        topic: str,
        difficulty: KnowledgeDifficulty,
        objectives: list[str],
        verification_method: str,
        source: str,
    ) -> KnowledgeNode:
        now = datetime.now(tz=UTC)
        try:
            node = KnowledgeNode(
                id=uuid4(),
                owner_user_id=owner_user_id,
                key=key.strip(),
                name=name.strip(),
                description=description.strip(),
                topic=topic.strip(),
                difficulty=difficulty,
                objectives=tuple(item.strip() for item in objectives if item.strip()),
                verification_method=verification_method.strip(),
                source=source.strip(),
                version=1,
                created_at=now,
                updated_at=now,
            )
        except KnowledgeDomainError as exc:
            raise ConflictError(str(exc)) from exc
        if any(item.key == node.key for item in self._uow.knowledge.list_for_owner(owner_user_id)):
            raise ConflictError("知识点标识已存在")
        self._uow.knowledge.add_node(node)
        self._commit()
        return node

    def create_relation(
        self,
        owner_user_id: UUID,
        *,
        source_node_id: UUID,
        target_node_id: UUID,
        relation_type: KnowledgeRelationType,
    ) -> KnowledgeRelation:
        graph = self.get_graph(owner_user_id)
        node_ids = {node.id for node in graph.nodes}
        if source_node_id not in node_ids or target_node_id not in node_ids:
            raise NotFoundError("知识点不存在")
        relation = KnowledgeRelation(
            id=uuid4(),
            owner_user_id=owner_user_id,
            source_node_id=source_node_id,
            target_node_id=target_node_id,
            relation_type=relation_type,
            created_at=datetime.now(tz=UTC),
        )
        try:
            graph.add_relation(relation)
        except KnowledgeDomainError as exc:
            raise ConflictError(str(exc)) from exc
        self._uow.knowledge.add_relation(relation)
        self._commit()
        return relation

    def _commit(self) -> None:
        try:
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise
