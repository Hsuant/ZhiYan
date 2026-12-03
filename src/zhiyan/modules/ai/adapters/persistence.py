from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from zhiyan.infrastructure.tables import AIExecutionRow
from zhiyan.modules.ai.application.models import (
    AICapability,
    AIExecutionRecord,
    AIExecutionStatus,
)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class SqlAlchemyAIExecutionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_idempotency(
        self,
        user_id: UUID,
        idempotency_key: str,
    ) -> AIExecutionRecord | None:
        row = self._session.scalar(
            select(AIExecutionRow).where(
                AIExecutionRow.user_id == user_id,
                AIExecutionRow.idempotency_key == idempotency_key,
            )
        )
        return self._to_domain(row) if row is not None else None

    def count_since(self, user_id: UUID, since: datetime) -> int:
        count = self._session.scalar(
            select(func.count())
            .select_from(AIExecutionRow)
            .where(
                AIExecutionRow.user_id == user_id,
                AIExecutionRow.created_at >= since,
            )
        )
        return int(count or 0)

    def add(self, record: AIExecutionRecord) -> None:
        self._session.add(self._to_row(record))

    def save(self, record: AIExecutionRecord) -> None:
        self._session.merge(self._to_row(record))

    def list_for_user(self, user_id: UUID, *, limit: int) -> list[AIExecutionRecord]:
        rows = self._session.scalars(
            select(AIExecutionRow)
            .where(AIExecutionRow.user_id == user_id)
            .order_by(AIExecutionRow.created_at.desc())
            .limit(limit)
        ).all()
        return [self._to_domain(row) for row in rows]

    @staticmethod
    def _to_row(record: AIExecutionRecord) -> AIExecutionRow:
        return AIExecutionRow(
            id=record.id,
            user_id=record.user_id,
            capability=record.capability.value,
            provider_name=record.provider_name,
            model_name=record.model_name,
            prompt_id=record.prompt_id,
            prompt_version=record.prompt_version,
            idempotency_key=record.idempotency_key,
            request_digest=record.request_digest,
            input_summary=record.input_summary,
            result_payload=record.result_payload,
            status=record.status.value,
            error_code=record.error_code,
            latency_ms=record.latency_ms,
            input_tokens=record.input_tokens,
            output_tokens=record.output_tokens,
            created_at=record.created_at,
            completed_at=record.completed_at,
        )

    @staticmethod
    def _to_domain(row: AIExecutionRow) -> AIExecutionRecord:
        return AIExecutionRecord(
            id=row.id,
            user_id=row.user_id,
            capability=AICapability(row.capability),
            provider_name=row.provider_name,
            model_name=row.model_name,
            prompt_id=row.prompt_id,
            prompt_version=row.prompt_version,
            idempotency_key=row.idempotency_key,
            request_digest=row.request_digest,
            input_summary=row.input_summary,
            result_payload=row.result_payload,
            status=AIExecutionStatus(row.status),
            error_code=row.error_code,
            latency_ms=row.latency_ms,
            input_tokens=row.input_tokens,
            output_tokens=row.output_tokens,
            created_at=_as_utc(row.created_at),
            completed_at=_as_utc(row.completed_at) if row.completed_at else None,
        )
