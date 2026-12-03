from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, Field, field_validator


class PluginLifecycleState(StrEnum):
    DISCOVERED = "discovered"
    VALIDATED = "validated"
    LOADED = "loaded"
    INITIALIZED = "initialized"
    ENABLED = "enabled"
    DISABLED = "disabled"
    UNLOADED = "unloaded"
    REJECTED = "rejected"
    FAILED = "failed"


class PluginHealthStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class PluginCapability(StrEnum):
    AI_PROVIDER = "ai_provider"
    LEARNING_CONTENT_PROVIDER = "learning_content_provider"
    ASSESSMENT_PROVIDER = "assessment_provider"
    RESOURCE_PROVIDER = "resource_provider"
    NOTIFICATION_PROVIDER = "notification_provider"
    ANALYTICS_ADAPTER = "analytics_adapter"


class PluginErrorPolicy(StrEnum):
    FAIL_CLOSED = "fail_closed"
    SKIP_AND_REPORT = "skip_and_report"
    DEGRADE = "degrade"


class PluginDependency(BaseModel):
    plugin_id: str = Field(pattern=r"^[a-z][a-z0-9]*(\.[a-z][a-z0-9_-]*)+$")
    version: str = Field(min_length=1)


class PluginManifest(BaseModel):
    plugin_id: str = Field(pattern=r"^[a-z][a-z0-9]*(\.[a-z][a-z0-9_-]*)+$")
    name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    description: str = Field(min_length=1)
    entry_point: str = Field(min_length=1)
    zhiyan_api_version: str = Field(min_length=1)
    dependencies: tuple[PluginDependency, ...] = ()
    permissions: frozenset[str] = Field(default_factory=frozenset)
    config_schema: dict[str, object] = Field(default_factory=dict)
    capabilities: frozenset[PluginCapability] = Field(default_factory=frozenset)
    error_policy: PluginErrorPolicy = PluginErrorPolicy.SKIP_AND_REPORT

    @field_validator(
        "plugin_id", "name", "version", "description", "entry_point", "zhiyan_api_version"
    )
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("value must not be empty")
        return normalized


class PluginHealth(BaseModel):
    status: PluginHealthStatus
    message: str | None = None
    checked_at: str | None = None


class Plugin(Protocol):
    @property
    def manifest(self) -> PluginManifest: ...

    @property
    def state(self) -> PluginLifecycleState: ...

    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def health(self) -> PluginHealth: ...
