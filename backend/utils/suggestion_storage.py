"""Stores the user's reactions to suggestions as JSON files."""

import json
import time
from pathlib import Path


class SuggestionStorage:
    """Writes each saved suggestion into its own JSON file, named by the time of the save."""

    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def save(self, suggestion: dict[str, object]) -> Path:
        self._directory.mkdir(parents=True, exist_ok=True)

        timestamp = time.strftime("%Y-%m-%d-%H-%M-%S")
        path = self._directory / f"{timestamp}.json"
        with path.open("w", encoding="utf-8") as file:
            json.dump(suggestion, file)

        return path
