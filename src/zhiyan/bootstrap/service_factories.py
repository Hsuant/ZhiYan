from collections.abc import Iterator

from zhiyan.core.config import Settings
from zhiyan.infrastructure.database import Database
from zhiyan.infrastructure.learning_task_access import SqlAlchemyLearningTaskAccess
from zhiyan.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from zhiyan.modules.ai.application.service import AIService
from zhiyan.modules.ai.providers import provider_map
from zhiyan.modules.identity.application.service import IdentityService
from zhiyan.modules.knowledge.application.service import KnowledgeService
from zhiyan.modules.learning.application.analytics import LearningAnalyticsService
from zhiyan.modules.learning.application.service import LearningService
from zhiyan.modules.learning.domain.planner import RuleBasedPathPlanner
from zhiyan.modules.resources.application.service import ResourceService


def identity_service_context(
    database: Database,
    session_ttl_hours: int,
) -> Iterator[IdentityService]:
    session = database.session_factory()
    try:
        yield IdentityService(
            SqlAlchemyUnitOfWork(session),
            session_ttl_hours=session_ttl_hours,
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def learning_service_context(database: Database) -> Iterator[LearningService]:
    session = database.session_factory()
    try:
        yield LearningService(
            SqlAlchemyUnitOfWork(session),
            RuleBasedPathPlanner(),
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def analytics_service_context(database: Database) -> Iterator[LearningAnalyticsService]:
    session = database.session_factory()
    try:
        yield LearningAnalyticsService(SqlAlchemyUnitOfWork(session))
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def knowledge_service_context(database: Database) -> Iterator[KnowledgeService]:
    session = database.session_factory()
    try:
        yield KnowledgeService(SqlAlchemyUnitOfWork(session))
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def ai_service_context(database: Database, settings: Settings) -> Iterator[AIService]:
    session = database.session_factory()
    try:
        yield AIService(
            SqlAlchemyUnitOfWork(session),
            provider_map(
                provider=settings.ai_provider,
                base_url=settings.ai_base_url,
                api_key=settings.ai_api_key,
                model=settings.ai_model,
                timeout_seconds=settings.ai_timeout_seconds,
                max_retries=settings.ai_max_retries,
            ),
            selected_provider=settings.ai_provider,
            daily_quota=settings.ai_daily_quota,
            fallback_enabled=settings.ai_fallback_enabled,
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def resource_service_context(database: Database) -> Iterator[ResourceService]:
    session = database.session_factory()
    try:
        yield ResourceService(
            SqlAlchemyUnitOfWork(session),
            SqlAlchemyLearningTaskAccess(session),
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
