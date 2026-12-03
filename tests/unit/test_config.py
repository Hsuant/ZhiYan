import pytest
from pydantic import ValidationError

from zhiyan.core.config import Environment, LogLevel, Settings


def test_default_settings_are_local_and_safe() -> None:
    settings = Settings(_env_file=None)

    assert settings.environment is Environment.LOCAL
    assert settings.debug is False
    assert settings.log_level is LogLevel.INFO
    assert settings.cors_origins == []
    assert settings.database_url.startswith("sqlite+pysqlite:///")
    assert settings.session_ttl_hours == 720


def test_environment_overrides_are_loaded(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZHIYAN_APP_NAME", "ZhiYan Test")
    monkeypatch.setenv("ZHIYAN_ENVIRONMENT", "test")
    monkeypatch.setenv("ZHIYAN_LOG_LEVEL", "WARNING")

    settings = Settings(_env_file=None)

    assert settings.app_name == "ZhiYan Test"
    assert settings.environment is Environment.TEST
    assert settings.log_level is LogLevel.WARNING


def test_wildcard_cors_is_rejected() -> None:
    with pytest.raises(ValidationError, match="wildcard CORS"):
        Settings(_env_file=None, cors_origins=["*"])


def test_production_debug_is_rejected() -> None:
    with pytest.raises(ValidationError, match="debug mode"):
        Settings(_env_file=None, environment=Environment.PRODUCTION, debug=True)


def test_invalid_log_level_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, log_level="TRACE")


def test_production_requires_postgresql() -> None:
    with pytest.raises(ValidationError, match="must use PostgreSQL"):
        Settings(
            _env_file=None,
            environment=Environment.PRODUCTION,
            database_url="sqlite+pysqlite:///production.db",
        )
