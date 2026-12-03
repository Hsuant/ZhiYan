from collections.abc import Callable, Iterator
from typing import Annotated, cast

from fastapi import APIRouter, Depends, Query, Request

from zhiyan.modules.knowledge.api.schemas import (
    CreateKnowledgeNodeRequest,
    CreateKnowledgeRelationRequest,
    KnowledgeGraphResponse,
    KnowledgeNodeResponse,
    KnowledgeRelationResponse,
)
from zhiyan.modules.knowledge.application.service import KnowledgeService
from zhiyan.shared.api.auth_context import current_user_id

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])


def get_knowledge_service(request: Request) -> Iterator[KnowledgeService]:
    factory = cast(
        Callable[[], Iterator[KnowledgeService]],
        request.app.state.knowledge_service_factory,
    )
    yield from factory()


def _node_response(node: object) -> KnowledgeNodeResponse:
    from zhiyan.modules.knowledge.domain.entities import KnowledgeNode

    assert isinstance(node, KnowledgeNode)
    return KnowledgeNodeResponse(
        id=node.id,
        owner_user_id=node.owner_user_id,
        key=node.key,
        name=node.name,
        description=node.description,
        topic=node.topic,
        difficulty=node.difficulty,
        objectives=list(node.objectives),
        verification_method=node.verification_method,
        source=node.source,
        version=node.version,
        created_at=node.created_at,
        updated_at=node.updated_at,
    )


@router.get("/graph", response_model=KnowledgeGraphResponse)
def get_graph(
    request: Request,
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
    topic: str | None = Query(default=None, max_length=120),
) -> KnowledgeGraphResponse:
    graph = service.get_graph(current_user_id(request), topic=topic)
    return KnowledgeGraphResponse(
        nodes=[_node_response(node) for node in graph.nodes],
        relations=[
            KnowledgeRelationResponse(
                id=relation.id,
                source_node_id=relation.source_node_id,
                target_node_id=relation.target_node_id,
                relation_type=relation.relation_type,
                created_at=relation.created_at,
            )
            for relation in graph.relations
        ],
    )


@router.post("/nodes", response_model=KnowledgeNodeResponse, status_code=201)
def create_node(
    payload: CreateKnowledgeNodeRequest,
    request: Request,
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
) -> KnowledgeNodeResponse:
    node = service.create_node(
        current_user_id(request),
        key=payload.key,
        name=payload.name,
        description=payload.description,
        topic=payload.topic,
        difficulty=payload.difficulty,
        objectives=payload.objectives,
        verification_method=payload.verification_method,
        source=payload.source,
    )
    return _node_response(node)


@router.post("/relations", response_model=KnowledgeRelationResponse, status_code=201)
def create_relation(
    payload: CreateKnowledgeRelationRequest,
    request: Request,
    service: Annotated[KnowledgeService, Depends(get_knowledge_service)],
) -> KnowledgeRelationResponse:
    relation = service.create_relation(
        current_user_id(request),
        source_node_id=payload.source_node_id,
        target_node_id=payload.target_node_id,
        relation_type=payload.relation_type,
    )
    return KnowledgeRelationResponse(
        id=relation.id,
        source_node_id=relation.source_node_id,
        target_node_id=relation.target_node_id,
        relation_type=relation.relation_type,
        created_at=relation.created_at,
    )
