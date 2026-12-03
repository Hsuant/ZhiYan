from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from zhiyan.infrastructure.tables import LearningRecommendationRow
from zhiyan.modules.learning.domain.recommendation import (
    LearningRecommendation,
    RecommendationStatus,
)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class SqlAlchemyLearningRecommendationRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_for_plan(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
    ) -> list[LearningRecommendation]:
        rows = self._session.scalars(
            select(LearningRecommendationRow)
            .where(
                LearningRecommendationRow.owner_user_id == owner_user_id,
                LearningRecommendationRow.plan_id == plan_id,
            )
            .order_by(LearningRecommendationRow.created_at.desc())
        ).all()
        return [self._to_domain(row) for row in rows]

    def get(
        self,
        recommendation_id: UUID,
        owner_user_id: UUID,
    ) -> LearningRecommendation | None:
        row = self._session.scalar(
            select(LearningRecommendationRow).where(
                LearningRecommendationRow.id == recommendation_id,
                LearningRecommendationRow.owner_user_id == owner_user_id,
            )
        )
        return self._to_domain(row) if row is not None else None

    def add_many(self, recommendations: list[LearningRecommendation]) -> None:
        for recommendation in recommendations:
            self._session.add(self._to_row(recommendation))

    def replace_suggested(
        self,
        owner_user_id: UUID,
        plan_id: UUID,
        recommendations: list[LearningRecommendation],
    ) -> None:
        self._session.execute(
            delete(LearningRecommendationRow).where(
                LearningRecommendationRow.owner_user_id == owner_user_id,
                LearningRecommendationRow.plan_id == plan_id,
                LearningRecommendationRow.status == RecommendationStatus.SUGGESTED.value,
            )
        )
        self.add_many(recommendations)

    def save(self, recommendation: LearningRecommendation) -> None:
        self._session.merge(self._to_row(recommendation))

    @staticmethod
    def _to_row(recommendation: LearningRecommendation) -> LearningRecommendationRow:
        return LearningRecommendationRow(
            id=recommendation.id,
            plan_id=recommendation.plan_id,
            owner_user_id=recommendation.owner_user_id,
            task_id=recommendation.task_id,
            title=recommendation.title,
            reason=recommendation.reason,
            basis=recommendation.basis,
            status=recommendation.status.value,
            created_at=recommendation.created_at,
            responded_at=recommendation.responded_at,
        )

    @staticmethod
    def _to_domain(row: LearningRecommendationRow) -> LearningRecommendation:
        return LearningRecommendation(
            id=row.id,
            plan_id=row.plan_id,
            owner_user_id=row.owner_user_id,
            task_id=row.task_id,
            title=row.title,
            reason=row.reason,
            basis=list(row.basis),
            status=RecommendationStatus(row.status),
            created_at=_as_utc(row.created_at),
            responded_at=_as_utc(row.responded_at) if row.responded_at else None,
        )
