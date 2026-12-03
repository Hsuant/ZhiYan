from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class KnowledgeDomainError(ValueError):
    pass


class KnowledgeRelationType(StrEnum):
    PREREQUISITE = "prerequisite"
    RELATED = "related"
    CONTAINS = "contains"
    EXTENDS = "extends"


class KnowledgeDifficulty(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


@dataclass(frozen=True)
class KnowledgeNode:
    id: UUID
    owner_user_id: UUID | None
    key: str
    name: str
    description: str
    topic: str
    difficulty: KnowledgeDifficulty
    objectives: tuple[str, ...]
    verification_method: str
    source: str
    version: int
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        if not 2 <= len(self.key.strip()) <= 120:
            raise KnowledgeDomainError("知识点标识长度必须为 2 到 120 个字符")
        if not 1 <= len(self.name.strip()) <= 160:
            raise KnowledgeDomainError("知识点名称长度必须为 1 到 160 个字符")
        if not 1 <= len(self.topic.strip()) <= 120:
            raise KnowledgeDomainError("知识点主题长度必须为 1 到 120 个字符")
        if not self.objectives:
            raise KnowledgeDomainError("知识点至少需要一个学习目标")


@dataclass(frozen=True)
class KnowledgeRelation:
    id: UUID
    owner_user_id: UUID | None
    source_node_id: UUID
    target_node_id: UUID
    relation_type: KnowledgeRelationType
    created_at: datetime

    def __post_init__(self) -> None:
        if self.source_node_id == self.target_node_id:
            raise KnowledgeDomainError("知识点不能与自身建立关系")


@dataclass
class KnowledgeGraph:
    nodes: list[KnowledgeNode]
    relations: list[KnowledgeRelation] = field(default_factory=list)

    def __post_init__(self) -> None:
        node_ids = {node.id for node in self.nodes}
        for relation in self.relations:
            if relation.source_node_id not in node_ids or relation.target_node_id not in node_ids:
                raise KnowledgeDomainError("知识关系引用了不存在的知识点")

    def add_relation(self, relation: KnowledgeRelation) -> None:
        if any(
            item.source_node_id == relation.source_node_id
            and item.target_node_id == relation.target_node_id
            and item.relation_type is relation.relation_type
            for item in self.relations
        ):
            raise KnowledgeDomainError("知识关系已存在")
        candidate = KnowledgeGraph(nodes=self.nodes, relations=[*self.relations, relation])
        if (
            relation.relation_type
            in {KnowledgeRelationType.PREREQUISITE, KnowledgeRelationType.CONTAINS}
            and candidate._has_cycle()
        ):
            raise KnowledgeDomainError("知识关系必须保持有向无环")
        self.relations.append(relation)

    def _has_cycle(self) -> bool:
        adjacency: dict[UUID, list[UUID]] = {node.id: [] for node in self.nodes}
        for relation in self.relations:
            if relation.relation_type in {
                KnowledgeRelationType.PREREQUISITE,
                KnowledgeRelationType.CONTAINS,
            }:
                adjacency[relation.source_node_id].append(relation.target_node_id)

        visiting: set[UUID] = set()
        visited: set[UUID] = set()

        def visit(node_id: UUID) -> bool:
            if node_id in visiting:
                return True
            if node_id in visited:
                return False
            visiting.add(node_id)
            for target in adjacency[node_id]:
                if visit(target):
                    return True
            visiting.remove(node_id)
            visited.add(node_id)
            return False

        return any(visit(node_id) for node_id in adjacency)
