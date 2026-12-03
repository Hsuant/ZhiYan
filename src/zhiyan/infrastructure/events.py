from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from zhiyan.core.events import DomainEvent
from zhiyan.infrastructure.tables import DomainEventRow


class SqlAlchemyDomainEventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: DomainEvent) -> None:
        self._session.add(
            DomainEventRow(
                id=event.id,
                event_type=event.event_type,
                occurred_at=event.occurred_at,
                aggregate_id=event.aggregate_id,
                owner_user_id=event.owner_user_id,
                payload=event.payload,
                version=event.version,
            )
        )

    def list_for_aggregate(self, aggregate_id: UUID) -> list[DomainEvent]:
        rows = self._session.scalars(
            select(DomainEventRow)
            .where(DomainEventRow.aggregate_id == aggregate_id)
            .order_by(DomainEventRow.occurred_at)
        ).all()
        return [
            DomainEvent(
                id=row.id,
                event_type=row.event_type,
                occurred_at=row.occurred_at,
                aggregate_id=row.aggregate_id,
                owner_user_id=row.owner_user_id,
                payload=row.payload,
                version=row.version,
            )
            for row in rows
        ]
