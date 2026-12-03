from zhiyan.plugins.contracts import (
    Plugin,
    PluginHealth,
    PluginHealthStatus,
    PluginLifecycleState,
    PluginManifest,
)


class PluginRegistryError(ValueError):
    pass


class StaticPluginRegistry:
    """Register first-party plugin instances without dynamic code loading."""

    def __init__(self, *, supported_api_version: str = "1") -> None:
        self._supported_api_version = supported_api_version
        self._plugins: dict[str, Plugin] = {}

    def register(self, plugin: Plugin) -> None:
        manifest = plugin.manifest
        if manifest.plugin_id in self._plugins:
            raise PluginRegistryError("plugin id is already registered")
        if manifest.zhiyan_api_version != self._supported_api_version:
            raise PluginRegistryError("plugin API version is not supported")
        if not manifest.capabilities:
            raise PluginRegistryError("plugin must declare at least one capability")
        if plugin.state not in {
            PluginLifecycleState.VALIDATED,
            PluginLifecycleState.DISABLED,
        }:
            raise PluginRegistryError("plugin must be validated or disabled before registration")
        self._plugins[manifest.plugin_id] = plugin

    def get(self, plugin_id: str) -> Plugin:
        try:
            return self._plugins[plugin_id]
        except KeyError as exc:
            raise PluginRegistryError("plugin is not registered") from exc

    def manifests(self) -> list[PluginManifest]:
        return sorted(
            (plugin.manifest for plugin in self._plugins.values()),
            key=lambda manifest: manifest.plugin_id,
        )

    async def health(self) -> list[tuple[str, PluginHealth]]:
        results: list[tuple[str, PluginHealth]] = []
        for plugin_id, plugin in sorted(self._plugins.items()):
            try:
                results.append((plugin_id, await plugin.health()))
            except Exception:
                results.append(
                    (
                        plugin_id,
                        PluginHealth(
                            status=PluginHealthStatus.UNHEALTHY,
                            message="health check failed",
                        ),
                    )
                )
        return results
