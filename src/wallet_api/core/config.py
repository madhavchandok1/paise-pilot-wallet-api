import os
from pathlib import Path


def get_database_path() -> Path:
    """Return the configured SQLite path, defaulting to ``wallet.db``."""
    return Path(os.environ.get("WALLET_DATABASE_PATH", "wallet.db"))
