"""Shared structured JSON logging for the wallet service."""

from datetime import datetime, timezone
import json
import logging
import os
import sys
from typing import Any


class JsonLogFormatter(logging.Formatter):
    """Format application logs as one JSON object per line."""

    EXTRA_FIELDS = (
        "request_id",
        "method",
        "route",
        "status_code",
        "duration_ms",
        "service",
        "version",
        "environment",
    )

    def format(self, record: logging.LogRecord) -> str:
        """Serialize a log record as one compact JSON line.

        Args:
            record: Standard Python log record with optional application fields.

        Returns:
            JSON text with UTC timestamp, severity, logger, message, and safe extras.
        """
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            ).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field_name in self.EXTRA_FIELDS:
            if hasattr(record, field_name):
                payload[field_name] = getattr(record, field_name)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


logger = logging.getLogger("small_wallet_api")
logger.propagate = False


def configure_logging() -> None:
    """Configure the shared application logger and JSON stdout handler.

    The handler is installed once, while the log level is refreshed on each call
    from ``APP_LOG_LEVEL`` (default ``INFO``).
    """
    configured_level = logging.getLevelName(
        os.environ.get("APP_LOG_LEVEL", "INFO").upper()
    )
    level = configured_level if isinstance(configured_level, int) else logging.INFO
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonLogFormatter())
        logger.addHandler(handler)

