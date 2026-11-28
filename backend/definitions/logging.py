import os
import time
from enum import StrEnum

TIMESTAMP = time.strftime("%Y-%m-%d-%H-%M-%S")
LOG_DIRECTORY = "logs"
LOG_FILE_PATH = os.path.join(LOG_DIRECTORY, f"{TIMESTAMP}-log.jsonl")
LOGGER_NAME = "llm_logger"


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
