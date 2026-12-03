from uuid import UUID

from fastapi import Request

from zhiyan.core.errors import AuthenticationError


def current_user_id(request: Request) -> UUID:
    user_id = getattr(request.state, "user_id", None)
    if not isinstance(user_id, UUID):
        raise AuthenticationError()
    return user_id
