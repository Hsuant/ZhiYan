from typing import ClassVar


class AppError(Exception):
    code: ClassVar[str] = "APPLICATION_ERROR"
    status_code: ClassVar[int] = 500
    default_message: ClassVar[str] = "Application error"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class BusinessError(AppError):
    code = "BUSINESS_RULE_VIOLATION"
    status_code = 400
    default_message = "The request violates a business rule"


class NotFoundError(AppError):
    code = "NOT_FOUND"
    status_code = 404
    default_message = "The requested resource was not found"


class AuthenticationError(AppError):
    code = "AUTHENTICATION_REQUIRED"
    status_code = 401
    default_message = "Authentication is required"


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    status_code = 403
    default_message = "Access is denied"


class ConflictError(AppError):
    code = "CONFLICT"
    status_code = 409
    default_message = "The request conflicts with current state"


class RateLimitError(AppError):
    code = "RATE_LIMITED"
    status_code = 429
    default_message = "Too many requests"


class ExternalDependencyError(AppError):
    code = "EXTERNAL_DEPENDENCY_UNAVAILABLE"
    status_code = 503
    default_message = "A required external dependency is unavailable"
