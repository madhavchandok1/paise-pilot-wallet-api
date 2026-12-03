"""Environment-backed application settings and service metadata."""

import os
from pathlib import Path
from urllib.parse import unquote, urlsplit

SERVICE_NAME = "small-wallet-api"
SERVICE_VERSION = "0.1.0"


def get_database_path() -> Path:
    """Resolve a SQLite URL or path, falling back to the local wallet file.

    Returns:
        Path parsed from ``WALLET_DATABASE_URL`` or ``DATABASE_URL`` when set;
        otherwise the ``WALLET_DATABASE_PATH`` value or ``wallet.db``.

    Raises:
        ValueError: If a configured database URL is not a supported file URL.
    """
    database_url = os.environ.get("WALLET_DATABASE_URL") or os.environ.get(
        "DATABASE_URL"
    )
    if not database_url:
        return Path(os.environ.get("WALLET_DATABASE_PATH", "wallet.db"))

    parsed_url = urlsplit(database_url)
    if (
        parsed_url.scheme != "sqlite"
        or parsed_url.netloc
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise ValueError(
            "Database URL must be a SQLite file URL without query parameters, "
            "for example sqlite:///wallet.db."
        )

    database_file = unquote(parsed_url.path)
    if database_file.startswith("//"):
        database_file = database_file[1:]
    elif database_file.startswith("/"):
        database_file = database_file[1:]
    if not database_file or database_file == ":memory:":
        raise ValueError("An on-disk SQLite database file URL is required.")
    return Path(database_file)


def get_environment() -> str:
    """Return the deployment environment label.

    Returns:
        The non-empty ``APP_ENV`` value, defaulting to ``development``.
    """
    return os.environ.get("APP_ENV", "development") or "development"

