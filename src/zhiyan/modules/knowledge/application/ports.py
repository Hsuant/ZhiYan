from typing import Protocol
from uuid import UUID

from zhiyan.modules.knowledge.domain.entities import KnowledgeNode, KnowledgeRelation


class KnowledgeRepository(Protocol):
    def list_for_owner(self, owner_user_id: UUID) -> list[KnowledgeNode]: ...

    def list_relations_for_owner(self, owner_user_id: UUID) -> list[KnowledgeRelation]: ...

    def add_node(self, node: KnowledgeNode) -> None: ...

    def add_relation(self, relation: KnowledgeRelation) -> None: ...


class KnowledgeUnitOfWork(Protocol):
    knowledge: KnowledgeRepository

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
