from collections.abc import Iterator
from contextlib import closing, contextmanager
import sqlite3
from pathlib import Path

from wallet_api.core.config import get_database_path


SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    account_id TEXT PRIMARY KEY,
    balance_paise INTEGER NOT NULL DEFAULT 0 CHECK (balance_paise >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(database_path: Path | None = None) -> sqlite3.Connection:
    """Open a SQLite connection with integrity checks enabled."""
    path = database_path or get_database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def transaction(
    database_path: Path | None = None,
    *,
    immediate: bool = False,
) -> Iterator[sqlite3.Connection]:
    """Yield a connection and commit on success, rolling back on failure."""
    connection = connect(database_path)
    try:
        if immediate:
            connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(database_path: Path | None = None) -> None:
    """Create the initial schema if it does not already exist."""
    with closing(connect(database_path)) as connection:
        connection.executescript(SCHEMA)
