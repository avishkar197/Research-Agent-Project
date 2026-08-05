from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Research Agent"
    app_env: str = "development"
    database_url: str = "sqlite:///./research_agent.db"
    jwt_secret: str = "change-me-before-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    chroma_path: str = "./data/chromadb"


@lru_cache
def get_settings() -> Settings:
    return Settings()

