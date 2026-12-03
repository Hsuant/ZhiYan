from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from zhiyan.modules.ai.application.models import AIExecutionRecord


class AIProviderError(Exception):
    code = "AI_PROVIDER_ERROR"


class AITransientError(AIProviderError):
    code = "AI_PROVIDER_TRANSIENT"


class AIPermanentError(AIProviderError):
    code = "AI_PROVIDER_PERMANENT"


class AIInvalidResponseError(AIProviderError):
    code = "AI_INVALID_RESPONSE"


class ProviderHealthStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass(frozen=True)
class ProviderHealth:
    status: ProviderHealthStatus
    message: str


@dataclass(frozen=True)
class AIProviderRequest:
    capability: str
    prompt_id: str
    prompt_version: str
    prompt: str
    payload: dict[str, object]


@dataclass(frozen=True)
class AIProviderResponse:
    payload: dict[str, object]
    provider_name: str
    model_name: str
    input_tokens: int | None = None
    output_tokens: int | None = None


class AIProvider(Protocol):
    @property
    def name(self) -> str: ...

    def generate(self, request: AIProviderRequest) -> AIProviderResponse: ...

    def health(self) -> ProviderHealth: ...


class AIExecutionRepository(Protocol):
    def get_by_idempotency(
        self,
        user_id: UUID,
        idempotency_key: str,
    ) -> AIExecutionRecord | None: ...

    def count_since(self, user_id: UUID, since: datetime) -> int: ...

    def add(self, record: AIExecutionRecord) -> None: ...

    def save(self, record: AIExecutionRecord) -> None: ...

    def list_for_user(self, user_id: UUID, *, limit: int) -> list[AIExecutionRecord]: ...


class AIUnitOfWork(Protocol):
    ai_executions: AIExecutionRepository

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
