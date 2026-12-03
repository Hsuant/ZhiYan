from typing import Literal, cast

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from zhiyan.core.config import Settings
from zhiyan.infrastructure.database import Database

router = APIRouter(prefix="/health", tags=["health"])


class LivenessResponse(BaseModel):
    status: Literal["ok"]
    service: str
    version: str


class ReadinessResponse(BaseModel):
    status: Literal["ready", "not_ready"]
    checks: dict[str, str]


@router.get("/live", response_model=LivenessResponse)
async def liveness(request: Request) -> LivenessResponse:
    settings = cast(Settings, request.app.state.settings)
    return LivenessResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
    )


@router.get("/ready", response_model=ReadinessResponse)
async def readiness(request: Request) -> ReadinessResponse | JSONResponse:
    database = cast(Database, request.app.state.database)
    try:
        database.check_connection()
        schema_ready = database.check_schema()
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": {"database": "unavailable"}},
        )
    if not schema_ready:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": {"database": "migration_required"}},
        )
    return ReadinessResponse(status="ready", checks={"database": "ok"})
