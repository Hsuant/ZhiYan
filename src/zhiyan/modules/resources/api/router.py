from collections.abc import Callable, Iterator
from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response

from zhiyan.modules.resources.api.schemas import CreateResourceRequest, ResourceResponse
from zhiyan.modules.resources.application.service import ResourceService
from zhiyan.modules.resources.domain.entities import LearningResource
from zhiyan.shared.api.auth_context import current_user_id

router = APIRouter(prefix="/api/v1/resources", tags=["resources"])


def get_resource_service(request: Request) -> Iterator[ResourceService]:
    factory = cast(
        Callable[[], Iterator[ResourceService]],
        request.app.state.resource_service_factory,
    )
    yield from factory()


def _response(resource: LearningResource) -> ResourceResponse:
    return ResourceResponse(
        id=resource.id,
        title=resource.title,
        description=resource.description,
        resource_type=resource.resource_type,
        url=resource.url,
        source_name=resource.source_name,
        language=resource.language,
        difficulty=resource.difficulty,
        knowledge_keys=list(resource.knowledge_keys),
        verification_status=resource.verification_status,
        created_at=resource.created_at,
        updated_at=resource.updated_at,
    )


@router.get("", response_model=list[ResourceResponse])
def list_resources(
    request: Request,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> list[ResourceResponse]:
    return [_response(item) for item in service.list_resources(current_user_id(request))]


@router.post("", response_model=ResourceResponse, status_code=201)
def create_resource(
    payload: CreateResourceRequest,
    request: Request,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> ResourceResponse:
    return _response(
        service.create_resource(
            current_user_id(request),
            title=payload.title,
            description=payload.description,
            resource_type=payload.resource_type,
            url=payload.url,
            source_name=payload.source_name,
            language=payload.language,
            difficulty=payload.difficulty,
            knowledge_keys=payload.knowledge_keys,
        )
    )


@router.delete("/{resource_id}", status_code=204)
def delete_resource(
    resource_id: UUID,
    request: Request,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> Response:
    service.delete_resource(current_user_id(request), resource_id)
    return Response(status_code=204)


@router.get(
    "/tasks/{plan_id}/{task_id}",
    response_model=list[ResourceResponse],
)
def list_task_resources(
    plan_id: UUID,
    task_id: UUID,
    request: Request,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> list[ResourceResponse]:
    return [
        _response(item)
        for item in service.list_task_resources(
            current_user_id(request),
            plan_id,
            task_id,
        )
    ]


@router.post("/{resource_id}/tasks/{plan_id}/{task_id}", status_code=204)
def attach_resource(
    resource_id: UUID,
    plan_id: UUID,
    task_id: UUID,
    request: Request,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> Response:
    service.attach_to_task(current_user_id(request), resource_id, plan_id, task_id)
    return Response(status_code=204)


@router.delete("/{resource_id}/tasks/{plan_id}/{task_id}", status_code=204)
def detach_resource(
    resource_id: UUID,
    plan_id: UUID,
    task_id: UUID,
    request: Request,
    service: Annotated[ResourceService, Depends(get_resource_service)],
) -> Response:
    service.unlink_from_task(current_user_id(request), resource_id, plan_id, task_id)
    return Response(status_code=204)
