from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from zhiyan.modules.knowledge.domain.entities import (
    KnowledgeDifficulty,
    KnowledgeRelationType,
)


class CreateKnowledgeNodeRequest(BaseModel):
    key: str = Field(min_length=2, max_length=120)
    name: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=2000)
    topic: str = Field(min_length=1, max_length=120)
    difficulty: KnowledgeDifficulty
    objectives: list[str] = Field(min_length=1, max_length=20)
    verification_method: str = Field(min_length=1, max_length=500)
    source: str = Field(min_length=1, max_length=500)

    @field_validator("key", "name", "description", "topic", "verification_method", "source")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class CreateKnowledgeRelationRequest(BaseModel):
    source_node_id: UUID
    target_node_id: UUID
    relation_type: KnowledgeRelationType


class KnowledgeNodeResponse(BaseModel):
    id: UUID
    owner_user_id: UUID | None
    key: str
    name: str
    description: str
    topic: str
    difficulty: KnowledgeDifficulty
    objectives: list[str]
    verification_method: str
    source: str
    version: int
    created_at: datetime
    updated_at: datetime


class KnowledgeRelationResponse(BaseModel):
    id: UUID
    source_node_id: UUID
    target_node_id: UUID
    relation_type: KnowledgeRelationType
    created_at: datetime


class KnowledgeGraphResponse(BaseModel):
    nodes: list[KnowledgeNodeResponse]
    relations: list[KnowledgeRelationResponse]
