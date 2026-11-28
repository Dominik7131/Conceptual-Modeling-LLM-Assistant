from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from definitions.logging import LogLevel

BACKEND_DIRECTORY = Path(__file__).parent.parent
ENV_FILE_PATH = BACKEND_DIRECTORY / ".env"


class Settings(BaseSettings):
    """Settings of the backend. An environment variable overrides the value from the `.env` file."""

    model_config = SettingsConfigDict(env_file=ENV_FILE_PATH, env_file_encoding="utf-8", extra="ignore")

    api_port: int = 5000
    llm_backend_url: str = "http://localhost:8080/v1"
    log_level: LogLevel = LogLevel.INFO
    morphodita_tagger_path: Path = Path("models/english-morphium-wsj-140407/english-morphium-wsj-140407.tagger")
