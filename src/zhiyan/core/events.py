from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class DomainEvent:
    id: UUID
    event_type: str
    occurred_at: datetime
    aggregate_id: UUID
    owner_user_id: UUID
    payload: dict[str, object] = field(default_factory=dict)
    version: int = 1


class DomainEventRepository(Protocol):
    def add(self, event: DomainEvent) -> None: ...
