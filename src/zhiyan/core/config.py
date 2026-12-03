from enum import StrEnum

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from zhiyan import __version__


class Environment(StrEnum):
    LOCAL = "local"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ZHIYAN_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "ZhiYan API"
    app_version: str = __version__
    environment: Environment = Environment.LOCAL
    debug: bool = False
    log_level: LogLevel = LogLevel.INFO
    docs_enabled: bool = True
    cors_origins: list[str] = Field(default_factory=list)
    database_url: str = "sqlite+pysqlite:///./.artifacts/zhiyan-dev.db"
    database_echo: bool = False
    session_ttl_hours: int = Field(default=720, ge=1, le=8760)
    ai_provider: str = "local"
    ai_model: str = "local-deterministic-v1"
    ai_base_url: str = "https://api.openai.com/v1"
    ai_api_key: str = ""
    ai_timeout_seconds: float = Field(default=20, ge=1, le=120)
    ai_max_retries: int = Field(default=2, ge=0, le=5)
    ai_daily_quota: int = Field(default=100, ge=1, le=10000)
    ai_fallback_enabled: bool = True

    @field_validator(
        "app_name",
        "app_version",
        "database_url",
        "ai_provider",
        "ai_model",
        "ai_base_url",
    )
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("value must not be empty")
        return normalized

    @field_validator("cors_origins")
    @classmethod
    def normalize_cors_origins(cls, value: list[str]) -> list[str]:
        normalized = [origin.strip().rstrip("/") for origin in value if origin.strip()]
        if "*" in normalized:
            raise ValueError("wildcard CORS origins are not allowed")
        return list(dict.fromkeys(normalized))

    @model_validator(mode="after")
    def validate_environment_constraints(self) -> "Settings":
        if self.environment is Environment.PRODUCTION and self.debug:
            raise ValueError("debug mode must be disabled in production")
        if self.environment is Environment.PRODUCTION and not self.database_url.startswith(
            ("postgresql+psycopg://", "postgresql://")
        ):
            raise ValueError("production database_url must use PostgreSQL")
        if self.ai_provider not in {"local", "openai_compatible"}:
            raise ValueError("ai_provider must be local or openai_compatible")
        if self.ai_provider == "openai_compatible" and not self.ai_api_key.strip():
            raise ValueError("ai_api_key is required for openai_compatible provider")
        return self

    @property
    def session_cookie_secure(self) -> bool:
        return self.environment is Environment.PRODUCTION


def load_settings() -> Settings:
    return Settings()
