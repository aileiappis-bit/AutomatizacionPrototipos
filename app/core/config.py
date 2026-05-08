from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Teams-to-Enterprise Generator"
    environment: str = "dev"
    database_url: str = "postgresql+psycopg://postgres:postgres@postgres:5432/generator"
    redis_url: str = "redis://redis:6379/0"
    jwt_secret: str = "change-me-in-production"
    output_dir: Path = Path("output")
    upload_dir: Path = Path("storage/uploads")
    whisper_provider: str = "openai"  # openai|local
    openai_api_key: str | None = None
    angular_major: str = "21"
    dotnet_target_framework: str = "net8.0"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="GENERATOR_", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
