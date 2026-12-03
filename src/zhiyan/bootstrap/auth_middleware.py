from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from zhiyan.core.errors import AuthenticationError
from zhiyan.infrastructure.database import Database
from zhiyan.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from zhiyan.modules.identity.application.service import IdentityService
from zhiyan.shared.api.errors import error_response

_PUBLIC_API_PATHS = {
    "/api/v1/auth/register",
    "/api/v1/auth/login",
}


class AuthenticationMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app: ASGIApp,
        *,
        database: Database,
        session_ttl_hours: int,
    ) -> None:
        super().__init__(app)
        self._database = database
        self._session_ttl_hours = session_ttl_hours

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if not self._requires_authentication(request):
            return await call_next(request)

        try:
            token = self._token_from_request(request)
        except AuthenticationError as exc:
            return error_response(
                request,
                status_code=exc.status_code,
                code=exc.code,
                message=exc.message,
            )
        session = self._database.session_factory()
        try:
            service = IdentityService(
                SqlAlchemyUnitOfWork(session),
                session_ttl_hours=self._session_ttl_hours,
            )
            user = service.authenticate(token)
        except AuthenticationError as exc:
            return error_response(
                request,
                status_code=exc.status_code,
                code=exc.code,
                message=exc.message,
            )
        finally:
            session.close()

        request.state.user_id = user.id
        request.state.user_email = user.email
        request.state.user_display_name = user.display_name
        return await call_next(request)

    @staticmethod
    def _requires_authentication(request: Request) -> bool:
        return request.url.path.startswith("/api/v1/") and request.url.path not in _PUBLIC_API_PATHS

    @staticmethod
    def _token_from_request(request: Request) -> str | None:
        authorization = request.headers.get("Authorization", "")
        if authorization:
            scheme, _, token = authorization.partition(" ")
            if scheme.lower() == "bearer" and token:
                return token
            raise AuthenticationError("认证格式无效")
        return request.cookies.get("zhiyan_session")
