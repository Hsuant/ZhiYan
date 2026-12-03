from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from zhiyan.modules.resources.domain.entities import (
    ResourceDifficulty,
    ResourceType,
    ResourceVerificationStatus,
)


class CreateResourceRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    resource_type: ResourceType
    url: str | None = Field(default=None, max_length=2000)
    source_name: str = Field(default="", max_length=200)
    language: str = Field(default="zh-CN", max_length=20)
    difficulty: ResourceDifficulty = ResourceDifficulty.BEGINNER
    knowledge_keys: list[str] = Field(default_factory=list, max_length=50)

    @field_validator("title", "description", "source_name", "language")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class ResourceResponse(BaseModel):
    id: UUID
    title: str
    description: str
    resource_type: ResourceType
    url: str | None
    source_name: str
    language: str
    difficulty: ResourceDifficulty
    knowledge_keys: list[str]
    verification_status: ResourceVerificationStatus
    created_at: datetime
    updated_at: datetime
