import json
import logging
from datetime import UTC, datetime
from typing import override


class JsonLogFormatter(logging.Formatter):
    """Format a log record as one JSON object on one line."""

    @override
    def format(self, record: logging.LogRecord) -> str:
        log: dict[str, str] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log["exception"] = self.formatException(record.exc_info)

        return json.dumps(log, ensure_ascii=False)
