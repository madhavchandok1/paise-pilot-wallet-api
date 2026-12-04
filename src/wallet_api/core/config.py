"""Environment-backed application settings and service metadata."""

import os
from pathlib import Path

SERVICE_NAME = "small-wallet-api"
SERVICE_VERSION = "0.1.0"


def get_database_path() -> Path:
    """Return the configured SQLite database file path.

    Returns:
        The path from ``WALLET_DATABASE_PATH``, or ``wallet.db`` by default.
    """
    return Path(os.environ.get("WALLET_DATABASE_PATH", "wallet.db"))


def get_environment() -> str:
    """Return the deployment environment label.

    Returns:
        The non-empty ``APP_ENV`` value, defaulting to ``development``.
    """
    return os.environ.get("APP_ENV", "development") or "development"

