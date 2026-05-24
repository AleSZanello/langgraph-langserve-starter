"""Application settings loaded from environment variables.

Single source of truth for runtime configuration. Uses pydantic-settings so
.env is auto-loaded and missing values fall back to safe defaults.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # LLM provider keys (any one is enough)
    google_api_key: str | None = None
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    fake_llm: bool = False

    # Optional tools
    tavily_api_key: str | None = None

    # Persistence
    checkpoint_db_path: str = "./checkpoints.sqlite"

    # Observability
    langfuse_public_key: str | None = None
    langfuse_secret_key: str | None = None
    langfuse_host: str = "https://cloud.langfuse.com"

    @property
    def llm_provider(self) -> Literal["gemini", "openai", "anthropic", "fake"]:
        if self.fake_llm:
            return "fake"
        if self.google_api_key:
            return "gemini"
        if self.openai_api_key:
            return "openai"
        if self.anthropic_api_key:
            return "anthropic"
        return "fake"

    @property
    def langfuse_enabled(self) -> bool:
        return bool(self.langfuse_public_key and self.langfuse_secret_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
