import asyncio

import pytest
from pydantic import ValidationError

from zhiyan.plugins import (
    PluginCapability,
    PluginHealth,
    PluginHealthStatus,
    PluginLifecycleState,
    PluginManifest,
    PluginRegistryError,
    StaticPluginRegistry,
)


def test_plugin_manifest_accepts_namespaced_identity() -> None:
    manifest = PluginManifest(
        plugin_id="com.example.export",
        name="Export",
        version="1.0.0",
        description="Exports approved data.",
        entry_point="example_export:plugin",
        zhiyan_api_version="1",
    )

    assert manifest.plugin_id == "com.example.export"
    assert manifest.permissions == frozenset()
    assert manifest.capabilities == frozenset()
    assert manifest.error_policy == "skip_and_report"


def test_plugin_manifest_rejects_unnamespaced_identity() -> None:
    with pytest.raises(ValidationError):
        PluginManifest(
            plugin_id="export",
            name="Export",
            version="1.0.0",
            description="Exports approved data.",
            entry_point="example_export:plugin",
            zhiyan_api_version="1",
        )


def test_plugin_manifest_declares_scoped_capability() -> None:
    manifest = PluginManifest(
        plugin_id="com.example.ai",
        name="Example AI",
        version="1.0.0",
        description="Provides an approved AI adapter.",
        entry_point="example_ai:plugin",
        zhiyan_api_version="1",
        capabilities={PluginCapability.AI_PROVIDER},
    )

    assert PluginCapability.AI_PROVIDER in manifest.capabilities


class FakePlugin:
    def __init__(self, plugin_id: str = "com.example.ai") -> None:
        self._manifest = PluginManifest(
            plugin_id=plugin_id,
            name="Example AI",
            version="1.0.0",
            description="Provides an approved AI adapter.",
            entry_point="example_ai:plugin",
            zhiyan_api_version="1",
            capabilities={PluginCapability.AI_PROVIDER},
        )
        self._state = PluginLifecycleState.VALIDATED

    @property
    def manifest(self) -> PluginManifest:
        return self._manifest

    @property
    def state(self) -> PluginLifecycleState:
        return self._state

    async def start(self) -> None:
        self._state = PluginLifecycleState.ENABLED

    async def stop(self) -> None:
        self._state = PluginLifecycleState.DISABLED

    async def health(self) -> PluginHealth:
        return PluginHealth(status=PluginHealthStatus.HEALTHY, message="ok")


def test_static_plugin_registry_validates_and_reports_health() -> None:
    registry = StaticPluginRegistry()
    plugin = FakePlugin()

    registry.register(plugin)

    assert registry.get("com.example.ai") is plugin
    results = asyncio.run(registry.health())
    assert results[0][0] == "com.example.ai"
    assert results[0][1].status is PluginHealthStatus.HEALTHY
    with pytest.raises(PluginRegistryError, match="already registered"):
        registry.register(plugin)
