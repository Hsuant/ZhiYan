from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from zhiyan.api.health import router as health_router
from zhiyan.bootstrap.lifespan import application_lifespan
from zhiyan.core.config import Settings, load_settings
from zhiyan.core.logging import configure_logging
from zhiyan.shared.api.errors import install_error_handlers
from zhiyan.shared.api.middleware import RequestIdMiddleware


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or load_settings()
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
    return app
