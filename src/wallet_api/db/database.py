"""SQLite schema, connection, transaction, and migration helpers."""

from collections.abc import Iterator
from contextlib import contextmanager
import re
import sqlite3
from pathlib import Path

from wallet_api.core.config import get_database_path


SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    account_id TEXT PRIMARY KEY,
    account_number TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    address TEXT NOT NULL,
    email TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    balance_paise INTEGER NOT NULL DEFAULT 0 CHECK (balance_paise >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
ACCOUNT_NUMBER_PREFIX = "WALT"
ACCOUNT_NUMBER_COUNT = 10_000


def connect(database_path: Path | None = None) -> sqlite3.Connection:
    """Open a configured SQLite connection with row access and FK checks enabled.

    Args:
        database_path: Optional database file override for tests or maintenance.

    Returns:
        An open SQLite connection using ``sqlite3.Row`` results.
    """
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
    """Manage a database transaction and always close its connection.

    Args:
        database_path: Optional database file override.
        immediate: Acquire SQLite's write reservation before yielding.

    Yields:
        An open connection. Successful work is committed; exceptions roll back.
    """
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
    """Create the schema and migrate profiles while preserving existing IDs.

    Args:
        database_path: Optional database file override.

    Raises:
        RuntimeError: If the legacy accounts cannot be assigned public numbers.
        sqlite3.Error: If schema creation or migration fails.
    """
    connection = connect(database_path)
    try:
        connection.executescript(SCHEMA)
        with connection:
            _ensure_account_profile_columns(connection)
            _backfill_account_numbers(connection)
            connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_accounts_account_number "
                "ON accounts (account_number)"
            )
    finally:
        connection.close()


def _ensure_account_profile_columns(connection: sqlite3.Connection) -> None:
    """Add profile columns missing from a database created by an older version.

    Args:
        connection: Open connection to the wallet database.
    """
    existing_columns = {
        row["name"] for row in connection.execute("PRAGMA table_info(accounts)")
    }
    additions = {
        "account_number": "TEXT",
        "first_name": "TEXT NOT NULL DEFAULT ''",
        "last_name": "TEXT NOT NULL DEFAULT ''",
        "address": "TEXT NOT NULL DEFAULT ''",
        "email": "TEXT NOT NULL DEFAULT ''",
        "phone_number": "TEXT NOT NULL DEFAULT ''",
    }
    for column_name, definition in additions.items():
        if column_name not in existing_columns:
            connection.execute(
                f"ALTER TABLE accounts ADD COLUMN {column_name} {definition}"
            )


def _backfill_account_numbers(connection: sqlite3.Connection) -> None:
    """Assign unique public numbers to legacy accounts that lack valid numbers.

    Args:
        connection: Open connection in the schema migration transaction.

    Raises:
        RuntimeError: If there are more legacy accounts than available numbers.
    """
    rows = connection.execute(
        "SELECT account_id, account_number FROM accounts ORDER BY created_at, account_id"
    ).fetchall()
    used_numbers: set[str] = set()
    rows_needing_number: list[sqlite3.Row] = []
    for row in rows:
        account_number = row["account_number"]
        if (
            isinstance(account_number, str)
            and re.fullmatch(
                rf"{re.escape(ACCOUNT_NUMBER_PREFIX)}[0-9]{{4}}",
                account_number,
            )
            and account_number not in used_numbers
        ):
            used_numbers.add(account_number)
        else:
            rows_needing_number.append(row)

    next_suffix = 0
    for row in rows_needing_number:
        while f"{ACCOUNT_NUMBER_PREFIX}{next_suffix:04d}" in used_numbers:
            next_suffix += 1
        if next_suffix >= ACCOUNT_NUMBER_COUNT:
            raise RuntimeError("No account numbers remain for existing accounts")
        account_number = f"{ACCOUNT_NUMBER_PREFIX}{next_suffix:04d}"
        connection.execute(
            "UPDATE accounts SET account_number = ? WHERE account_id = ?",
            (account_number, row["account_id"]),
        )
        used_numbers.add(account_number)

