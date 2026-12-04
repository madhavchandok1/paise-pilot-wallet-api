import json
import logging

from wallet_api.core.logging import JsonLogFormatter, logger


def test_json_log_formatter_includes_level_message_and_safe_request_context() -> None:
    record = logging.LogRecord(
        name=logger.name,
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="http_request_completed",
        args=(),
        exc_info=None,
    )
    record.request_id = "request-123"
    record.method = "GET"
    record.route = "/accounts/{account_number}/balance"
    record.status_code = 200
    record.duration_ms = 2.5

    entry = json.loads(JsonLogFormatter().format(record))

    assert entry["level"] == "INFO"
    assert entry["logger"] == "small_wallet_api"
    assert entry["message"] == "http_request_completed"
    assert entry["request_id"] == "request-123"
    assert entry["route"] == "/accounts/{account_number}/balance"
    assert entry["status_code"] == 200
    assert entry["duration_ms"] == 2.5
    assert entry["timestamp"].endswith("Z")


def test_shared_logger_is_a_single_named_logger() -> None:
    same_logger = logging.getLogger("small_wallet_api")

    assert same_logger is logger
