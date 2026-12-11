from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_env: Literal["development", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: str
    gemini_api_key: SecretStr
    gemini_agent_model: str = "gemini-3.5-flash-lite"
    gemini_judge_model: str = "gemini-3.5-pro"


@lru_cache
def get_settings() -> Settings:
    return Settings()
