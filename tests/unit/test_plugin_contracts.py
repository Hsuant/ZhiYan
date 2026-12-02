import pytest
from pydantic import ValidationError

from zhiyan.plugins import PluginManifest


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
