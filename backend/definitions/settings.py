from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE_PATH = Path(__file__).parent.parent / ".env"


class Settings(BaseSettings):
    """Settings of the backend. An environment variable overrides the value from the `.env` file."""

    model_config = SettingsConfigDict(env_file=ENV_FILE_PATH, env_file_encoding="utf-8", extra="ignore")

    api_port: int = 5000
    llm_backend_url: str = "http://localhost:8080/v1"
