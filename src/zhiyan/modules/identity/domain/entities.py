import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class IdentityDomainError(ValueError):
    pass


@dataclass(frozen=True)
class EmailAddress:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if len(normalized) > 254 or not _EMAIL_PATTERN.fullmatch(normalized):
            raise IdentityDomainError("请输入有效的邮箱地址")
        object.__setattr__(self, "value", normalized)


@dataclass
class User:
    id: UUID
    email: str
    display_name: str
    password_hash: str
    is_active: bool
    created_at: datetime
    last_login_at: datetime | None = None

    @classmethod
    def register(
        cls,
        *,
        user_id: UUID,
        email: EmailAddress,
        display_name: str,
        password_hash: str,
        now: datetime,
    ) -> "User":
        normalized_name = display_name.strip()
        if not 1 <= len(normalized_name) <= 80:
            raise IdentityDomainError("显示名称长度必须为 1 到 80 个字符")
        if not password_hash:
            raise IdentityDomainError("密码哈希不能为空")
        return cls(
            id=user_id,
            email=email.value,
            display_name=normalized_name,
            password_hash=password_hash,
            is_active=True,
            created_at=now,
        )

    def record_login(self, now: datetime) -> None:
        if not self.is_active:
            raise IdentityDomainError("账户已停用")
        self.last_login_at = now

    def rename(self, display_name: str) -> None:
        normalized_name = display_name.strip()
        if not 1 <= len(normalized_name) <= 80:
            raise IdentityDomainError("显示名称长度必须为 1 到 80 个字符")
        self.display_name = normalized_name

    def deactivate(self) -> None:
        self.is_active = False


@dataclass
class AuthSession:
    id: UUID
    user_id: UUID
    token_hash: str
    expires_at: datetime
    created_at: datetime
    revoked_at: datetime | None = None

    @classmethod
    def issue(
        cls,
        *,
        session_id: UUID,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
        now: datetime,
    ) -> "AuthSession":
        if not token_hash or expires_at <= now:
            raise IdentityDomainError("无效的会话")
        return cls(
            id=session_id,
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            created_at=now,
        )

    def is_valid(self, now: datetime) -> bool:
        return self.revoked_at is None and self.expires_at > now

    def revoke(self, now: datetime) -> None:
        if self.revoked_at is None:
            self.revoked_at = now


@dataclass(frozen=True)
class AuthenticatedUser:
    id: UUID
    email: str
    display_name: str


def utc_now() -> datetime:
    return datetime.now(tz=UTC)


@dataclass
class IdentitySnapshot:
    user: User
    sessions: list[AuthSession] = field(default_factory=list)
