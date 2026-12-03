from functools import partial
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from zhiyan.api.health import router as health_router
from zhiyan.bootstrap.auth_middleware import AuthenticationMiddleware
from zhiyan.bootstrap.lifespan import application_lifespan
from zhiyan.bootstrap.service_factories import (
    ai_service_context,
    analytics_service_context,
    identity_service_context,
    knowledge_service_context,
    learning_service_context,
    resource_service_context,
)
from zhiyan.core.config import Settings, load_settings
from zhiyan.core.logging import configure_logging
from zhiyan.infrastructure.database import Database
from zhiyan.modules.ai.api.router import router as ai_router
from zhiyan.modules.identity.api.router import router as identity_router
from zhiyan.modules.knowledge.api.router import router as knowledge_router
from zhiyan.modules.learning.api.analytics_router import router as analytics_router
from zhiyan.modules.learning.api.router import router as learning_router
from zhiyan.modules.resources.api.router import router as resource_router
from zhiyan.shared.api.errors import install_error_handlers
from zhiyan.shared.api.middleware import RequestIdMiddleware


def create_app(
    settings: Settings | None = None,
    database: Database | None = None,
) -> FastAPI:
    app_settings = settings or load_settings()
    app_database = database or Database(
        app_settings.database_url,
        echo=app_settings.database_echo,
    )
    configure_logging(app_settings)

    app = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        debug=app_settings.debug,
        docs_url="/docs" if app_settings.docs_enabled else None,
        redoc_url="/redoc" if app_settings.docs_enabled else None,
        openapi_url="/openapi.json" if app_settings.docs_enabled else None,
        lifespan=application_lifespan,
    )
    app.state.settings = app_settings
    app.state.database = app_database
    app.state.identity_service_factory = partial(
        identity_service_context,
        app_database,
        app_settings.session_ttl_hours,
    )
    app.state.learning_service_factory = partial(learning_service_context, app_database)
    app.state.analytics_service_factory = partial(analytics_service_context, app_database)
    app.state.knowledge_service_factory = partial(knowledge_service_context, app_database)
    app.state.ai_service_factory = partial(
        ai_service_context,
        app_database,
        app_settings,
    )
    app.state.resource_service_factory = partial(resource_service_context, app_database)

    app.add_middleware(
        AuthenticationMiddleware,
        database=app_database,
        session_ttl_hours=app_settings.session_ttl_hours,
    )
    app.add_middleware(RequestIdMiddleware)
    if app_settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=app_settings.cors_origins,
            allow_credentials=False,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
        )

    install_error_handlers(app)
    app.include_router(health_router)
    app.include_router(identity_router)
    app.include_router(learning_router)
    app.include_router(analytics_router)
    app.include_router(knowledge_router)
    app.include_router(ai_router)
    app.include_router(resource_router)

    static_dir = Path(__file__).resolve().parents[1] / "web" / "static"
    app.mount("/app", StaticFiles(directory=static_dir, html=True), name="web")

    @app.get("/", include_in_schema=False)
    async def root() -> RedirectResponse:
        return RedirectResponse("/app/")

    return app
