from pathlib import Path

import pytest

from definitions.settings import Settings


@pytest.fixture
def env_file_path(tmp_path: Path) -> Path:
    env_file_path = tmp_path / ".env"
    env_file_path.write_text(
        "API_PORT=5001\nLLM_BACKEND_URL=http://llm-server:9090/v1\nMORPHODITA_TAGGER_PATH=/models/english.tagger\n",
        encoding="utf-8",
    )
    return env_file_path


def test_settings_are_loaded_from_env_file(env_file_path: Path) -> None:
    settings = Settings(_env_file=env_file_path)

    assert settings.api_port == 5001
    assert settings.llm_backend_url == "http://llm-server:9090/v1"
    assert settings.morphodita_tagger_path == Path("/models/english.tagger")


def test_missing_env_file_keeps_defaults(tmp_path: Path) -> None:
    settings = Settings(_env_file=tmp_path / ".env")

    assert settings.api_port == 5000
    assert settings.llm_backend_url == "http://localhost:8080/v1"
    assert settings.morphodita_tagger_path == Path(
        "models/english-morphium-wsj-140407/english-morphium-wsj-140407.tagger"
    )
