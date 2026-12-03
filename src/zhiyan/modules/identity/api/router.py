from collections.abc import Callable, Iterator
from typing import cast

from fastapi import APIRouter, Depends, Request, Response

from zhiyan.core.config import Settings
from zhiyan.modules.identity.api.schemas import (
    LoginRequest,
    RegisterRequest,
    SessionResponse,
    UpdateProfileRequest,
    UserResponse,
)
from zhiyan.modules.identity.application.service import IdentityService, SessionResult
from zhiyan.modules.identity.domain.entities import AuthenticatedUser, User
from zhiyan.shared.api.auth_context import current_user_id

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
SESSION_COOKIE = "zhiyan_session"


def get_identity_service(request: Request) -> Iterator[IdentityService]:
    factory = cast(
        Callable[[], Iterator[IdentityService]],
        request.app.state.identity_service_factory,
    )
    yield from factory()


def get_settings(request: Request) -> Settings:
    settings = request.app.state.settings
    if not isinstance(settings, Settings):
        raise RuntimeError("Application settings are unavailable")
    return settings


def _user_response(user: User | AuthenticatedUser) -> UserResponse:
    return UserResponse(id=user.id, email=user.email, display_name=user.display_name)


def _set_session_cookie(
    response: Response,
    settings: Settings,
    result: SessionResult,
) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=result.token,
        max_age=settings.session_ttl_hours * 3600,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post("/register", response_model=SessionResponse, status_code=201)
def register(
    payload: RegisterRequest,
    response: Response,
    service: IdentityService = Depends(get_identity_service),
    settings: Settings = Depends(get_settings),
) -> SessionResponse:
    result = service.register(
        email=payload.email,
        display_name=payload.display_name,
        password=payload.password,
    )
    _set_session_cookie(response, settings, result)
    return SessionResponse(
        user=_user_response(result.user),
        access_token=result.token,
        expires_at=result.expires_at,
    )


@router.post("/login", response_model=SessionResponse)
def login(
    payload: LoginRequest,
    response: Response,
    service: IdentityService = Depends(get_identity_service),
    settings: Settings = Depends(get_settings),
) -> SessionResponse:
    result = service.login(email=payload.email, password=payload.password)
    _set_session_cookie(response, settings, result)
    return SessionResponse(
        user=_user_response(result.user),
        access_token=result.token,
        expires_at=result.expires_at,
    )


@router.post("/logout", status_code=204)
def logout(
    response: Response,
    request: Request,
    service: IdentityService = Depends(get_identity_service),
    settings: Settings = Depends(get_settings),
) -> None:
    token = request.cookies.get(SESSION_COOKIE)
    authorization = request.headers.get("Authorization", "")
    if authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    service.logout(token)
    response.delete_cookie(
        SESSION_COOKIE,
        path="/",
        secure=settings.session_cookie_secure,
        httponly=True,
        samesite="lax",
    )


@router.get("/me", response_model=UserResponse)
def me(request: Request) -> UserResponse:
    return UserResponse(
        id=current_user_id(request),
        email=str(request.state.user_email),
        display_name=str(request.state.user_display_name),
    )


@router.patch("/me", response_model=UserResponse)
def update_profile(
    payload: UpdateProfileRequest,
    request: Request,
    service: IdentityService = Depends(get_identity_service),
) -> UserResponse:
    updated = service.update_profile(current_user_id(request), payload.display_name)
    return _user_response(updated)


@router.delete("/me", status_code=204)
def delete_account(
    request: Request,
    service: IdentityService = Depends(get_identity_service),
) -> None:
    service.delete_account(current_user_id(request))
