import sqlite3
from uuid import uuid4


def create_account(connection: sqlite3.Connection) -> sqlite3.Row:
    account_id = str(uuid4())
    connection.execute(
        "INSERT INTO accounts (account_id) VALUES (?)",
        (account_id,),
    )
    account = connection.execute(
        "SELECT account_id, balance_paise FROM accounts WHERE account_id = ?",
        (account_id,),
    ).fetchone()
    if account is None:
        raise RuntimeError("Created account could not be read back")
    return account


def get_account(connection: sqlite3.Connection, account_id: str) -> sqlite3.Row | None:
    return connection.execute(
        "SELECT account_id, balance_paise FROM accounts WHERE account_id = ?",
        (account_id,),
    ).fetchone()


def update_balance(
    connection: sqlite3.Connection,
    account_id: str,
    amount_paise: int,
) -> sqlite3.Row | None:
    connection.execute(
        "UPDATE accounts SET balance_paise = balance_paise + ? WHERE account_id = ?",
        (amount_paise, account_id),
    )
    return get_account(connection, account_id)


def set_balance(
    connection: sqlite3.Connection,
    account_id: str,
    balance_paise: int,
) -> None:
    connection.execute(
        "UPDATE accounts SET balance_paise = ? WHERE account_id = ?",
        (balance_paise, account_id),
    )
