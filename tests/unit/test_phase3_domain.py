from datetime import UTC, datetime
from uuid import uuid4

import pytest

from zhiyan.modules.ai.application.models import (
    DraftStage,
    DraftTask,
    PathDraftResult,
)
from zhiyan.modules.knowledge.domain.entities import (
    KnowledgeDifficulty,
    KnowledgeDomainError,
    KnowledgeGraph,
    KnowledgeNode,
    KnowledgeRelation,
    KnowledgeRelationType,
)
from zhiyan.modules.resources.domain.entities import ResourceDomainError, validate_resource_url


def _knowledge_node(name: str) -> KnowledgeNode:
    now = datetime.now(tz=UTC)
    return KnowledgeNode(
        id=uuid4(),
        owner_user_id=uuid4(),
        key=name.lower(),
        name=name,
        description="test",
        topic="Python",
        difficulty=KnowledgeDifficulty.BEGINNER,
        objectives=("test",),
        verification_method="exercise",
        source="test",
        version=1,
        created_at=now,
        updated_at=now,
    )


def test_knowledge_graph_rejects_prerequisite_cycle() -> None:
    first = _knowledge_node("First")
    second = _knowledge_node("Second")
    graph = KnowledgeGraph(nodes=[first, second])
    now = datetime.now(tz=UTC)
    graph.add_relation(
        KnowledgeRelation(
            id=uuid4(),
            owner_user_id=first.owner_user_id,
            source_node_id=first.id,
            target_node_id=second.id,
            relation_type=KnowledgeRelationType.PREREQUISITE,
            created_at=now,
        )
    )

    with pytest.raises(KnowledgeDomainError, match="无环"):
        graph.add_relation(
            KnowledgeRelation(
                id=uuid4(),
                owner_user_id=first.owner_user_id,
                source_node_id=second.id,
                target_node_id=first.id,
                relation_type=KnowledgeRelationType.PREREQUISITE,
                created_at=now,
            )
        )


def test_path_draft_rejects_cyclic_task_dependencies() -> None:
    with pytest.raises(ValueError, match="acyclic"):
        PathDraftResult(
            title="Test path",
            summary="summary",
            warnings=[],
            stages=[
                DraftStage(
                    title="Stage",
                    objective="objective",
                    tasks=[
                        DraftTask(
                            key="one",
                            title="One",
                            objective="objective",
                            completion_criteria="criteria",
                            estimated_minutes=30,
                            depends_on=["two"],
                        ),
                        DraftTask(
                            key="two",
                            title="Two",
                            objective="objective",
                            completion_criteria="criteria",
                            estimated_minutes=30,
                            depends_on=["one"],
                        ),
                    ],
                )
            ],
        )


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "http://127.0.0.1/private",
        "http://10.0.0.1/private",
        "http://localhost/private",
        "https://user:password@example.com/resource",
    ],
)
def test_resource_url_rejects_unsafe_targets(url: str) -> None:
    with pytest.raises(ResourceDomainError):
        validate_resource_url(url)
