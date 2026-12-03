"""Low-level account queries and balance mutations using SQLite connections."""

import sqlite3
from uuid import uuid4

from wallet_api.db.database import ACCOUNT_NUMBER_COUNT, ACCOUNT_NUMBER_PREFIX


class AccountNumberExhaustedError(Exception):
    """Raised when the finite public account number range is exhausted."""


def create_account(
    connection: sqlite3.Connection,
    *,
    first_name: str,
    last_name: str,
    address: str,
    email: str,
    phone_number: str,
) -> sqlite3.Row:
    """Insert a new account and assign its UUID and next public number.

    Args:
        connection: Active SQLite connection inside a write transaction.
        first_name: Account holder's first name.
        last_name: Account holder's last name.
        address: Account holder's postal address.
        email: Validated contact email.
        phone_number: Contact phone number stored as text.

    Returns:
        The inserted account's public profile and initial balance.

    Raises:
        AccountNumberExhaustedError: If all public numbers have been allocated.
        RuntimeError: If the inserted row cannot be read back.
    """
    highest_number = connection.execute(
        """
        SELECT MAX(CAST(SUBSTR(account_number, ?) AS INTEGER))
        FROM accounts
        WHERE account_number GLOB ?
        """,
        (
            len(ACCOUNT_NUMBER_PREFIX) + 1,
            f"{ACCOUNT_NUMBER_PREFIX}[0-9][0-9][0-9][0-9]",
        ),
    ).fetchone()[0]
    next_number = 0 if highest_number is None else highest_number + 1
    if next_number >= ACCOUNT_NUMBER_COUNT:
        raise AccountNumberExhaustedError

    account_id = str(uuid4())
    account_number = f"{ACCOUNT_NUMBER_PREFIX}{next_number:04d}"
    connection.execute(
        """
        INSERT INTO accounts (
            account_id,
            account_number,
            first_name,
            last_name,
            address,
            email,
            phone_number
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            account_id,
            account_number,
            first_name,
            last_name,
            address,
            email,
            phone_number,
        ),
    )
    account = connection.execute(
        """
        SELECT account_number, first_name, last_name, address, email, phone_number,
               balance_paise
        FROM accounts WHERE account_id = ?
        """,
        (account_id,),
    ).fetchone()
    if account is None:
        raise RuntimeError("Created account could not be read back")
    return account


def get_account(connection: sqlite3.Connection, account_number: str) -> sqlite3.Row | None:
    """Find an account by its public account number.

    Args:
        connection: Open SQLite connection.
        account_number: Public wallet number, for example ``WALT0001``.

    Returns:
        The account row, or ``None`` when no account matches.
    """
    return connection.execute(
        """
        SELECT account_id, account_number, first_name, last_name, address,
               email, phone_number, balance_paise
        FROM accounts WHERE account_number = ?
        """,
        (account_number,),
    ).fetchone()


def _get_account_by_id(
    connection: sqlite3.Connection,
    account_id: str,
) -> sqlite3.Row | None:
    """Fetch the public profile for an internal account UUID.

    Args:
        connection: Open SQLite connection.
        account_id: Internal UUID primary key.

    Returns:
        Updated account row, or ``None`` if the UUID does not exist.
    """
    return connection.execute(
        """
        SELECT account_number, first_name, last_name, address, email, phone_number,
               balance_paise
        FROM accounts WHERE account_id = ?
        """,
        (account_id,),
    ).fetchone()


def update_balance(
    connection: sqlite3.Connection,
    account_id: str,
    amount_paise: int,
) -> sqlite3.Row | None:
    """Add a signed paise delta to an account balance.

    Args:
        connection: Open SQLite connection in a write transaction.
        account_id: Internal UUID primary key.
        amount_paise: Integer delta to apply.

    Returns:
        Account row after the update, or ``None`` if it was not found.
    """
    connection.execute(
        "UPDATE accounts SET balance_paise = balance_paise + ? WHERE account_id = ?",
        (amount_paise, account_id),
    )
    return _get_account_by_id(connection, account_id)


def set_balance(
    connection: sqlite3.Connection,
    account_id: str,
    balance_paise: int,
) -> None:
    """Set an account balance to a specific paise amount.

    Args:
        connection: Open SQLite connection in a write transaction.
        account_id: Internal UUID primary key.
        balance_paise: New non-negative integer balance.
    """
    connection.execute(
        "UPDATE accounts SET balance_paise = ? WHERE account_id = ?",
        (balance_paise, account_id),
    )

