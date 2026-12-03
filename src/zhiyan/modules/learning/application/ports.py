from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from zhiyan.core.events import DomainEventRepository
from zhiyan.modules.learning.domain.entities import LearningPlan
from zhiyan.modules.learning.domain.enums import PlanStatus
from zhiyan.modules.learning.domain.recommendation import LearningRecommendation


@dataclass(frozen=True)
class PlanSummary:
    id: UUID
    title: str
    topic: str
    status: PlanStatus
    current_version: int
    task_count: int
    completed_task_count: int
    updated_at: datetime


@dataclass(frozen=True)
class PlanPage:
    items: list[PlanSummary]
    total: int


class LearningPlanRepository(Protocol):
    def get(self, plan_id: UUID, owner_user_id: UUID) -> LearningPlan | None: ...

    def get_by_idempotency(
        self,
        owner_user_id: UUID,
        idempotency_key: str,
    ) -> LearningPlan | None: ...

    def add(self, plan: LearningPlan) -> None: ...

    def save(self, plan: LearningPlan) -> None: ...

    def list_for_owner(
        self,
        owner_user_id: UUID,
        *,
        offset: int,
        limit: int,
    ) -> PlanPage: ...

    def delete(self, plan_id: UUID, owner_user_id: UUID) -> None: ...


class LearningRecommendationRepository(Protocol):
    def list_for_plan(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
    ) -> list[LearningRecommendation]: ...

    def get(
        self,
        recommendation_id: UUID,
        owner_user_id: UUID,
    ) -> LearningRecommendation | None: ...

    def add_many(self, recommendations: list[LearningRecommendation]) -> None: ...

    def replace_suggested(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        recommendations: list[LearningRecommendation],
    ) -> None: ...

    def save(self, recommendation: LearningRecommendation) -> None: ...


class LearningUnitOfWork(Protocol):
    plans: LearningPlanRepository
    recommendations: LearningRecommendationRepository
    events: DomainEventRepository

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
