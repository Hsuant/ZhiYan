from sqlalchemy.orm import Session

from zhiyan.core.events import DomainEventRepository
from zhiyan.infrastructure.events import SqlAlchemyDomainEventRepository
from zhiyan.modules.ai.adapters.persistence import SqlAlchemyAIExecutionRepository
from zhiyan.modules.ai.ports import AIExecutionRepository
from zhiyan.modules.identity.adapters.persistence import (
    SqlAlchemyAuthSessionRepository,
    SqlAlchemyUserRepository,
)
from zhiyan.modules.identity.application.ports import AuthSessionRepository, UserRepository
from zhiyan.modules.knowledge.adapters.persistence import SqlAlchemyKnowledgeRepository
from zhiyan.modules.knowledge.application.ports import KnowledgeRepository
from zhiyan.modules.learning.adapters.persistence import SqlAlchemyLearningPlanRepository
from zhiyan.modules.learning.adapters.recommendation_persistence import (
    SqlAlchemyLearningRecommendationRepository,
)
from zhiyan.modules.learning.application.ports import (
    LearningPlanRepository,
    LearningRecommendationRepository,
)
from zhiyan.modules.resources.adapters.persistence import SqlAlchemyResourceRepository
from zhiyan.modules.resources.application.ports import ResourceRepository


class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session) -> None:
        self._session = session
        self.users: UserRepository = SqlAlchemyUserRepository(session)
        self.sessions: AuthSessionRepository = SqlAlchemyAuthSessionRepository(session)
        self.plans: LearningPlanRepository = SqlAlchemyLearningPlanRepository(session)
        self.knowledge: KnowledgeRepository = SqlAlchemyKnowledgeRepository(session)
        self.ai_executions: AIExecutionRepository = SqlAlchemyAIExecutionRepository(session)
        self.resources: ResourceRepository = SqlAlchemyResourceRepository(session)
        self.recommendations: LearningRecommendationRepository = (
            SqlAlchemyLearningRecommendationRepository(session)
        )
        self.events: DomainEventRepository = SqlAlchemyDomainEventRepository(session)

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()
