from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from zhiyan.core.errors import AuthenticationError, ConflictError, NotFoundError
from zhiyan.modules.identity.application.ports import IdentityUnitOfWork
from zhiyan.modules.identity.domain.entities import (
    AuthenticatedUser,
    AuthSession,
    EmailAddress,
    IdentityDomainError,
    User,
)
from zhiyan.shared.security import (
    hash_password,
    hash_session_token,
    new_session_token,
    verify_password,
)


@dataclass(frozen=True)
class SessionResult:
    user: User
    token: str
    expires_at: datetime


class IdentityService:
    def __init__(
        self,
        uow: IdentityUnitOfWork,
        *,
        session_ttl_hours: int,
    ) -> None:
        self._uow = uow
        self._session_ttl = timedelta(hours=session_ttl_hours)

    def register(self, *, email: str, display_name: str, password: str) -> SessionResult:
        try:
            normalized_email = EmailAddress(email)
            user = User.register(
                user_id=uuid4(),
                email=normalized_email,
                display_name=display_name,
                password_hash=hash_password(password),
                now=datetime.now(tz=UTC),
            )
        except IdentityDomainError as exc:
            raise ConflictError(str(exc)) from exc

        if self._uow.users.get_by_email(user.email) is not None:
            raise ConflictError("该邮箱已注册")

        session, session_result = self._issue_session(user)
        self._uow.users.add(user)
        self._uow.sessions.add(session)
        self._commit()
        return session_result

    def login(self, *, email: str, password: str) -> SessionResult:
        try:
            normalized_email = EmailAddress(email).value
        except IdentityDomainError as exc:
            raise AuthenticationError("邮箱或密码不正确") from exc

        user = self._uow.users.get_by_email(normalized_email)
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            raise AuthenticationError("邮箱或密码不正确")

        user.record_login(datetime.now(tz=UTC))
        session, result = self._issue_session(user)
        self._uow.users.save(user)
        self._uow.sessions.add(session)
        self._commit()
        return result

    def authenticate(self, token: str | None) -> AuthenticatedUser:
        if not token:
            raise AuthenticationError()
        session = self._uow.sessions.get_by_token_hash(hash_session_token(token))
        now = datetime.now(tz=UTC)
        if session is None or not session.is_valid(now):
            raise AuthenticationError("会话已失效，请重新登录")
        user = self._uow.users.get_by_id(session.user_id)
        if user is None or not user.is_active:
            raise AuthenticationError("会话已失效，请重新登录")
        return AuthenticatedUser(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
        )

    def logout(self, token: str | None) -> None:
        if not token:
            return
        session = self._uow.sessions.get_by_token_hash(hash_session_token(token))
        if session is None or not session.is_valid(datetime.now(tz=UTC)):
            return
        session.revoke(datetime.now(tz=UTC))
        self._uow.sessions.save(session)
        self._commit()

    def get_user(self, user_id: UUID) -> User:
        user = self._uow.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("用户不存在")
        return user

    def update_profile(self, user_id: UUID, display_name: str) -> User:
        user = self.get_user(user_id)
        try:
            user.rename(display_name)
        except IdentityDomainError as exc:
            raise ConflictError(str(exc)) from exc
        self._uow.users.save(user)
        self._commit()
        return user

    def delete_account(self, user_id: UUID) -> None:
        user = self.get_user(user_id)
        user.deactivate()
        self._uow.sessions.delete_for_user(user.id)
        self._uow.users.delete(user.id)
        self._commit()

    def _issue_session(self, user: User) -> tuple[AuthSession, SessionResult]:
        token = new_session_token()
        now = datetime.now(tz=UTC)
        expires_at = now + self._session_ttl
        session = AuthSession.issue(
            session_id=uuid4(),
            user_id=user.id,
            token_hash=hash_session_token(token),
            expires_at=expires_at,
            now=now,
        )
        return session, SessionResult(user=user, token=token, expires_at=expires_at)

    def _commit(self) -> None:
        try:
            self._uow.commit()
        except Exception:
            self._uow.rollback()
            raise
