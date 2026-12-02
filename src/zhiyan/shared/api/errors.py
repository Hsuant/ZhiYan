import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from zhiyan.core.errors import AppError
from zhiyan.core.logging import request_id_var

logger = logging.getLogger(__name__)

_HTTP_ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "REQUEST_VALIDATION_FAILED",
    429: "RATE_LIMITED",
    503: "SERVICE_UNAVAILABLE",
}

_HTTP_ERROR_MESSAGES = {
    400: "The request could not be processed",
    401: "Authentication is required",
    403: "Access is denied",
    404: "The requested resource was not found",
    405: "The HTTP method is not allowed",
    409: "The request conflicts with current state",
    422: "Request validation failed",
    429: "Too many requests",
    503: "The service is temporarily unavailable",
}


def _request_id(request: Request) -> str:
    value = getattr(request.state, "request_id", request_id_var.get())
    return str(value)


def _error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
) -> JSONResponse:
    response = JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": _request_id(request),
            }
        },
    )
    response.headers["X-Request-ID"] = _request_id(request)
    return response


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        extra = {"request_id": _request_id(request)}
        if exc.status_code >= 500:
            logger.error("%s: %s", exc.code, exc.message, extra=extra, exc_info=exc)
        else:
            logger.warning("%s: %s", exc.code, exc.message, extra=extra)
        return _error_response(
            request,
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.warning(
            "Request validation failed for %s %s with %d error(s)",
            request.method,
            request.url.path,
            len(exc.errors()),
            extra={"request_id": _request_id(request)},
        )
        return _error_response(
            request,
            status_code=422,
            code="REQUEST_VALIDATION_FAILED",
            message="Request validation failed",
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        status_code = int(exc.status_code)
        code = _HTTP_ERROR_CODES.get(status_code, f"HTTP_{status_code}")
        message = _HTTP_ERROR_MESSAGES.get(status_code, "The request failed")
        return _error_response(
            request,
            status_code=status_code,
            code=code,
            message=message,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "Unhandled application error for %s %s",
            request.method,
            request.url.path,
            exc_info=exc,
            extra={"request_id": _request_id(request)},
        )
        return _error_response(
            request,
            status_code=500,
            code="INTERNAL_ERROR",
            message="An internal error occurred",
        )
