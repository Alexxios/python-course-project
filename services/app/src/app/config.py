"""Environment configuration; settings never read .env implicitly."""

from typing import Annotated, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

RateLimit = Annotated[str, Field(pattern=r"^[1-9][0-9]*/(second|minute|hour|day)$")]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    database_url: str = "sqlite+aiosqlite:///learning.sqlite3"
    access_token_seconds: int = Field(default=900, ge=60, le=86400)
    refresh_token_seconds: int = Field(default=604800, ge=300, le=2592000)
    docs_enabled: bool = False
    metrics_port: int | None = Field(default=None, ge=1, le=65535)
    otel_exporter_otlp_logs_endpoint: str | None = None
    allowed_hosts: list[str] = ["localhost", "127.0.0.1", "[::1]", "test", "testserver"]
    rate_limit_enabled: bool = True
    rate_limit_storage_uri: str = "memory://"
    rate_limit_default: RateLimit = "120/minute"
    rate_limit_auth: RateLimit = "5/minute"
    rate_limit_refresh: RateLimit = "30/minute"
    quiz_generator: Literal["local", "openai"] = "local"
    openai_api_key: SecretStr | None = None
    openai_model: str | None = None
