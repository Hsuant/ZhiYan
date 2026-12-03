"""Plugin contracts. No dynamic loading is implemented."""

from zhiyan.plugins.contracts import (
    Plugin,
    PluginCapability,
    PluginDependency,
    PluginErrorPolicy,
    PluginHealth,
    PluginHealthStatus,
    PluginLifecycleState,
    PluginManifest,
)
from zhiyan.plugins.registry import PluginRegistryError, StaticPluginRegistry

__all__ = [
    "Plugin",
    "PluginCapability",
    "PluginDependency",
    "PluginErrorPolicy",
    "PluginHealth",
    "PluginHealthStatus",
    "PluginLifecycleState",
    "PluginManifest",
    "PluginRegistryError",
    "StaticPluginRegistry",
]
