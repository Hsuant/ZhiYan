import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from time import perf_counter
from typing import TypeVar
from uuid import UUID, uuid4

from pydantic import BaseModel, ValidationError

from zhiyan.core.errors import ExternalDependencyError, RateLimitError
from zhiyan.modules.ai.application.models import (
    AICapability,
    AIExecutionRecord,
    AIExecutionStatus,
)
from zhiyan.modules.ai.ports import (
    AIInvalidResponseError,
    AIPermanentError,
    AIProvider,
    AIProviderError,
    AIProviderRequest,
    AITransientError,
    AIUnitOfWork,
)
from zhiyan.modules.ai.prompts import get_prompt

_ModelT = TypeVar("_ModelT", bound=BaseModel)


@dataclass(frozen=True)
class AIExecutionResult:
    execution: AIExecutionRecord
    replayed: bool


class AIService:
    def __init__(
        self,
        uow: AIUnitOfWork,
        providers: dict[str, AIProvider],
        *,
        selected_provider: str,
        daily_quota: int,
        fallback_enabled: bool,
    ) -> None:
        self._uow = uow
        self._providers = providers
        self._selected_provider = selected_provider
        self._daily_quota = daily_quota
        self._fallback_enabled = fallback_enabled

    def execute_validated(
        self,
        user_id: UUID,
        capability: AICapability,
        payload: dict[str, object],
        idempotency_key: str,
        result_type: type[_ModelT],
    ) -> tuple[_ModelT, AIExecutionResult]:
        existing = self._uow.ai_executions.get_by_idempotency(user_id, idempotency_key)
        if existing is not None:
            if existing.status is AIExecutionStatus.SUCCEEDED and existing.result_payload:
                return result_type.model_validate(existing.result_payload), AIExecutionResult(
                    execution=existing,
                    replayed=True,
                )
            raise ExternalDependencyError("该幂等请求先前执行失败，请使用新的请求标识重新发起")
        since = datetime.now(tz=UTC) - timedelta(hours=24)
        if self._uow.ai_executions.count_since(user_id, since) >= self._daily_quota:
            raise RateLimitError("已达到当前 24 小时的 AI 调用配额")

        prompt = get_prompt(capability)
        digest = hashlib.sha256(
            json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        now = datetime.now(tz=UTC)
        record = AIExecutionRecord(
            id=uuid4(),
            user_id=user_id,
            capability=capability,
            provider_name=self._selected_provider,
            model_name="",
            prompt_id=prompt.prompt_id,
            prompt_version=prompt.version,
            idempotency_key=idempotency_key,
            request_digest=digest,
            input_summary=json.dumps(payload, ensure_ascii=False)[:300],
            result_payload=None,
            status=AIExecutionStatus.RUNNING,
            error_code=None,
            latency_ms=None,
            input_tokens=None,
            output_tokens=None,
            created_at=now,
            completed_at=None,
        )
        self._uow.ai_executions.add(record)
        self._commit()

        provider = self._providers[self._selected_provider]
        started = perf_counter()
        try:
            response = provider.generate(
                AIProviderRequest(
                    capability=capability.value,
                    prompt_id=prompt.prompt_id,
                    prompt_version=prompt.version,
                    prompt=prompt.template,
                    payload=payload,
                )
            )
            parsed = result_type.model_validate(response.payload)
        except (AITransientError, AIInvalidResponseError, ValidationError) as exc:
            if self._fallback_enabled and provider.name != "local":
                try:
                    fallback = self._providers["local"]
                    response = fallback.generate(
                        AIProviderRequest(
                            capability=capability.value,
                            prompt_id=prompt.prompt_id,
                            prompt_version=prompt.version,
                            prompt=prompt.template,
                            payload=payload,
                        )
                    )
                    parsed = result_type.model_validate(response.payload)
                except (AIProviderError, ValidationError) as fallback_exc:
                    self._fail(record, "AI_FALLBACK_FAILED", started)
                    raise ExternalDependencyError("AI 服务暂不可用，未修改任何学习数据") from (
                        fallback_exc
                    )
            else:
                self._fail(record, getattr(exc, "code", "AI_INVALID_RESPONSE"), started)
                raise ExternalDependencyError("AI 返回内容不可用，未修改任何学习数据") from exc
        except AIPermanentError as exc:
            self._fail(record, exc.code, started)
            raise ExternalDependencyError("AI Provider 配置或请求无效，请联系管理员") from exc
        except AIProviderError as exc:
            self._fail(record, exc.code, started)
            raise ExternalDependencyError("AI 服务暂不可用，未修改任何学习数据") from exc

        completed_at = datetime.now(tz=UTC)
        record = record.model_copy(
            update={
                "provider_name": response.provider_name,
                "model_name": response.model_name,
                "result_payload": parsed.model_dump(mode="json"),
                "status": AIExecutionStatus.SUCCEEDED,
                "latency_ms": round((perf_counter() - started) * 1000),
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "completed_at": completed_at,
            }
        )
        self._uow.ai_executions.save(record)
        self._commit()
        return parsed, AIExecutionResult(execution=record, replayed=False)

    def executions(self, user_id: UUID, *, limit: int = 20) -> list[AIExecutionRecord]:
        return self._uow.ai_executions.list_for_user(user_id, limit=limit)

    def health(self) -> list[tuple[str, str, str]]:
        return [
            (name, provider.health().status.value, provider.health().message)
            for name, provider in self._providers.items()
        ]

    def _fail(self, record: AIExecutionRecord, code: str, started: float) -> None:
        failed = record.model_copy(
            update={
                "status": AIExecutionStatus.FAILED,
                "error_code": code,
                "latency_ms": round((perf_counter() - started) * 1000),
                "completed_at": datetime.now(tz=UTC),
            }
        )
        self._uow.ai_executions.save(failed)
        self._commit()

    def _commit(self) -> None:
        try:
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise
