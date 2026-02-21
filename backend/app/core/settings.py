from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "mysql+pymysql://user:password@mysql:3306/linkedin_signal_ai"
    redis_url: str = "redis://redis:6379/0"

    openai_api_key: str | None = None

    app_env: str = "dev"
    cors_origins: str = "http://localhost:5173"

    rate_limit_rpm: int = 30
    cache_ttl_seconds: int = 86400

    api_title: str = "LinkedIn Signal Analyzer API"

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
