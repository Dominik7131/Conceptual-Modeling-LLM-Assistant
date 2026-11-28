import json
import logging

from utils.json_log_formatter import JsonLogFormatter

LOGGER_NAME = "test_logger"
# 2024-05-06 07:08:09.123 UTC
CREATED_SECONDS = 1714979289.123


def _create_log_record(message: str, error: BaseException | None = None) -> logging.LogRecord:
    log_record = logging.LogRecord(
        name=LOGGER_NAME,
        level=logging.WARNING,
        pathname=__file__,
        lineno=1,
        msg=message,
        args=None,
        exc_info=(type(error), error, error.__traceback__) if error else None,
    )
    log_record.created = CREATED_SECONDS
    return log_record


def test_format_returns_json_object_with_timestamp() -> None:
    formatted_log = JsonLogFormatter().format(_create_log_record("Original text not found"))

    assert json.loads(formatted_log) == {
        "timestamp": "2024-05-06T07:08:09.123+00:00",
        "level": "WARNING",
        "logger": LOGGER_NAME,
        "message": "Original text not found",
    }


def test_format_keeps_multiline_message_on_one_line() -> None:
    message = 'Sending this prompt to llm:\nsystem: "žluťoučký"'

    formatted_log = JsonLogFormatter().format(_create_log_record(message))

    assert "\n" not in formatted_log
    assert json.loads(formatted_log)["message"] == message


def test_format_adds_exception() -> None:
    try:
        raise ValueError("invalid item")
    except ValueError as error:
        log_record = _create_log_record("Invalid item", error=error)

    formatted_log = JsonLogFormatter().format(log_record)

    exception = json.loads(formatted_log)["exception"]
    assert exception.startswith("Traceback")
    assert exception.endswith("ValueError: invalid item")
