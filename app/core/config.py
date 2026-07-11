from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PolicyLens"
    app_version: str = "0.1.0"
    app_env: str = "local"
    debug: bool = False

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    local_llm_base_url: str = "http://localhost:11434"
    local_llm_model: str = "qwen3:1.7b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()