from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from zhiyan.infrastructure.tables import AuthSessionRow, UserRow
from zhiyan.modules.identity.domain.entities import AuthSession, User


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class SqlAlchemyUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_email(self, email: str) -> User | None:
        row = self._session.scalar(select(UserRow).where(UserRow.email == email))
        return self._to_domain(row) if row is not None else None

    def get_by_id(self, user_id: UUID) -> User | None:
        row = self._session.get(UserRow, user_id)
        return self._to_domain(row) if row is not None else None

    def add(self, user: User) -> None:
        self._session.add(self._to_row(user))

    def save(self, user: User) -> None:
        self._session.merge(self._to_row(user))

    def delete(self, user_id: UUID) -> None:
        row = self._session.get(UserRow, user_id)
        if row is not None:
            self._session.delete(row)

    @staticmethod
    def _to_row(user: User) -> UserRow:
        return UserRow(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
            password_hash=user.password_hash,
            is_active=user.is_active,
            created_at=user.created_at,
            last_login_at=user.last_login_at,
        )

    @staticmethod
    def _to_domain(row: UserRow) -> User:
        return User(
            id=row.id,
            email=row.email,
            display_name=row.display_name,
            password_hash=row.password_hash,
            is_active=row.is_active,
            created_at=_as_utc(row.created_at),
            last_login_at=_as_utc(row.last_login_at) if row.last_login_at else None,
        )


class SqlAlchemyAuthSessionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_token_hash(self, token_hash: str) -> AuthSession | None:
        row = self._session.scalar(
            select(AuthSessionRow).where(AuthSessionRow.token_hash == token_hash)
        )
        return self._to_domain(row) if row is not None else None

    def add(self, auth_session: AuthSession) -> None:
        self._session.add(self._to_row(auth_session))

    def save(self, auth_session: AuthSession) -> None:
        self._session.merge(self._to_row(auth_session))

    def delete_for_user(self, user_id: UUID) -> None:
        self._session.execute(delete(AuthSessionRow).where(AuthSessionRow.user_id == user_id))

    def delete_expired(self, now: datetime) -> None:
        self._session.execute(delete(AuthSessionRow).where(AuthSessionRow.expires_at <= now))

    @staticmethod
    def _to_row(auth_session: AuthSession) -> AuthSessionRow:
        return AuthSessionRow(
            id=auth_session.id,
            user_id=auth_session.user_id,
            token_hash=auth_session.token_hash,
            expires_at=auth_session.expires_at,
            created_at=auth_session.created_at,
            revoked_at=auth_session.revoked_at,
        )

    @staticmethod
    def _to_domain(row: AuthSessionRow) -> AuthSession:
        return AuthSession(
            id=row.id,
            user_id=row.user_id,
            token_hash=row.token_hash,
            expires_at=_as_utc(row.expires_at),
            created_at=_as_utc(row.created_at),
            revoked_at=_as_utc(row.revoked_at) if row.revoked_at else None,
        )
