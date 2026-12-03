import ipaddress
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from urllib.parse import urlparse
from uuid import UUID


class ResourceDomainError(ValueError):
    pass


class ResourceType(StrEnum):
    ARTICLE = "article"
    DOCUMENT = "document"
    VIDEO = "video"
    COURSE = "course"
    BOOK = "book"
    NOTE = "note"


class ResourceDifficulty(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ResourceVerificationStatus(StrEnum):
    UNVERIFIED = "unverified"
    VERIFIED = "verified"
    REJECTED = "rejected"


@dataclass(frozen=True)
class LearningResource:
    id: UUID
    owner_user_id: UUID
    title: str
    description: str
    resource_type: ResourceType
    url: str | None
    source_name: str
    language: str
    difficulty: ResourceDifficulty
    knowledge_keys: tuple[str, ...]
    verification_status: ResourceVerificationStatus
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        if not 1 <= len(self.title.strip()) <= 200:
            raise ResourceDomainError("资源名称长度必须为 1 到 200 个字符")
        if len(self.description.strip()) > 2000:
            raise ResourceDomainError("资源描述不能超过 2000 个字符")
        if self.url:
            validate_resource_url(self.url)
        elif self.resource_type not in {ResourceType.NOTE, ResourceType.BOOK}:
            raise ResourceDomainError("该资源类型需要有效链接")


def validate_resource_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ResourceDomainError("资源链接只允许 http 或 https 协议")
    if parsed.username or parsed.password:
        raise ResourceDomainError("资源链接不能包含登录凭证")
    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise ResourceDomainError("资源链接缺少主机名")
    if hostname == "localhost" or hostname.endswith(".local"):
        raise ResourceDomainError("资源链接不能指向本地主机")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        return
    if (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
    ):
        raise ResourceDomainError("资源链接不能指向私有或保留地址")
