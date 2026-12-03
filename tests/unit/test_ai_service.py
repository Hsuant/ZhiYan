from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from zhiyan.core.errors import RateLimitError
from zhiyan.modules.ai.application.models import (
    AICapability,
    AIExecutionRecord,
    AIExecutionStatus,
    GoalAnalysisResult,
)
from zhiyan.modules.ai.application.service import AIService
from zhiyan.modules.ai.ports import (
    AIProvider,
    AIProviderRequest,
    AIProviderResponse,
    AITransientError,
    ProviderHealth,
    ProviderHealthStatus,
)
from zhiyan.modules.ai.providers import LocalDeterministicProvider


class MemoryExecutionRepository:
    def __init__(self) -> None:
        self.records: list[AIExecutionRecord] = []

    def get_by_idempotency(
        self,
        user_id: UUID,
        idempotency_key: str,
    ) -> AIExecutionRecord | None:
        return next(
            (
                record
                for record in self.records
                if record.user_id == user_id and record.idempotency_key == idempotency_key
            ),
            None,
        )

    def count_since(self, user_id: UUID, since: datetime) -> int:
        return sum(
            record.user_id == user_id and record.created_at >= since for record in self.records
        )

    def add(self, record: AIExecutionRecord) -> None:
        self.records.append(record)

    def save(self, record: AIExecutionRecord) -> None:
        self.records = [record if item.id == record.id else item for item in self.records]

    def list_for_user(self, user_id: UUID, *, limit: int) -> list[AIExecutionRecord]:
        return [record for record in self.records if record.user_id == user_id][:limit]


class MemoryUnitOfWork:
    def __init__(self) -> None:
        self.ai_executions = MemoryExecutionRepository()

    def commit(self) -> None:
        return None

    def rollback(self) -> None:
        return None


class FailingProvider:
    @property
    def name(self) -> str:
        return "failing"

    def generate(self, request: AIProviderRequest) -> AIProviderResponse:
        raise AITransientError("temporary outage")

    def health(self) -> ProviderHealth:
        return ProviderHealth(ProviderHealthStatus.UNHEALTHY, "down")


def _payload() -> dict[str, object]:
    return {"text": "我想学习 Python", "topic": "Python"}


def test_ai_service_falls_back_to_local_provider() -> None:
    uow = MemoryUnitOfWork()
    providers: dict[str, AIProvider] = {
        "failing": FailingProvider(),
        "local": LocalDeterministicProvider(),
    }
    service = AIService(
        uow,
        providers,
        selected_provider="failing",
        daily_quota=10,
        fallback_enabled=True,
    )

    result, execution = service.execute_validated(
        uuid4(),
        AICapability.GOAL_ANALYSIS,
        _payload(),
        "fallback-request",
        GoalAnalysisResult,
    )

    assert result.topic == "Python"
    assert execution.execution.provider_name == "local"
    assert execution.execution.status is AIExecutionStatus.SUCCEEDED


def test_ai_service_enforces_user_quota() -> None:
    uow = MemoryUnitOfWork()
    user_id = uuid4()
    uow.ai_executions.records.append(
        AIExecutionRecord(
            id=uuid4(),
            user_id=user_id,
            capability=AICapability.GOAL_ANALYSIS,
            provider_name="local",
            model_name="local-deterministic-v1",
            prompt_id="goal_analysis",
            prompt_version="1.0.0",
            idempotency_key="previous",
            request_digest="digest",
            input_summary="{}",
            result_payload=None,
            status=AIExecutionStatus.SUCCEEDED,
            error_code=None,
            latency_ms=1,
            input_tokens=None,
            output_tokens=None,
            created_at=datetime.now(tz=UTC),
            completed_at=datetime.now(tz=UTC),
        )
    )
    service = AIService(
        uow,
        {"local": LocalDeterministicProvider()},
        selected_provider="local",
        daily_quota=1,
        fallback_enabled=False,
    )

    with pytest.raises(RateLimitError):
        service.execute_validated(
            user_id,
            AICapability.GOAL_ANALYSIS,
            _payload(),
            "quota-request",
            GoalAnalysisResult,
        )
