from pathlib import Path

import pytest
from pydantic import ValidationError

from definitions.logging import LogLevel
from definitions.settings import Settings

SETTING_VARIABLES = ["API_PORT", "LLM_BACKEND_URL", "LOG_LEVEL", "MORPHODITA_TAGGER_PATH"]


@pytest.fixture(autouse=True)
def _without_setting_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    for variable in SETTING_VARIABLES:
        monkeypatch.delenv(variable, raising=False)


@pytest.fixture
def env_file_path(tmp_path: Path) -> Path:
    env_file_path = tmp_path / ".env"
    env_file_path.write_text(
        "API_PORT=5001\nLLM_BACKEND_URL=http://llm-server:9090/v1\nLOG_LEVEL=WARNING\n"
        "MORPHODITA_TAGGER_PATH=/models/english.tagger\n",
        encoding="utf-8",
    )
    return env_file_path


def test_settings_are_loaded_from_env_file(env_file_path: Path) -> None:
    settings = Settings(_env_file=env_file_path)

    assert settings.api_port == 5001
    assert settings.llm_backend_url == "http://llm-server:9090/v1"
    assert settings.log_level == LogLevel.WARNING
    assert settings.morphodita_tagger_path == Path("/models/english.tagger")


def test_missing_env_file_keeps_defaults(tmp_path: Path) -> None:
    settings = Settings(_env_file=tmp_path / ".env")

    assert settings.api_port == 5000
    assert settings.llm_backend_url == "http://localhost:8080/v1"
    assert settings.log_level == LogLevel.INFO
    assert settings.morphodita_tagger_path == Path(
        "models/english-morphium-wsj-140407/english-morphium-wsj-140407.tagger"
    )


def test_environment_variable_overrides_env_file(env_file_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("API_PORT", "5002")

    settings = Settings(_env_file=env_file_path)

    assert settings.api_port == 5002
    assert settings.llm_backend_url == "http://llm-server:9090/v1"


def test_unknown_log_level_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "VERBOSE")

    with pytest.raises(ValidationError):
        Settings(_env_file=tmp_path / ".env")
