from contextlib import closing
import sqlite3
import uuid

from wallet_api.db.database import connect, initialize_database


def test_existing_account_database_is_migrated_without_changing_uuid(
    tmp_path,
) -> None:
    database_path = tmp_path / "legacy-wallet.sqlite3"
    existing_account_id = str(uuid.uuid4())

    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE accounts (
                account_id TEXT PRIMARY KEY,
                balance_paise INTEGER NOT NULL DEFAULT 0 CHECK (balance_paise >= 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            "INSERT INTO accounts (account_id, balance_paise) VALUES (?, ?)",
            (existing_account_id, 825),
        )

    initialize_database(database_path)

    with closing(connect(database_path)) as connection:
        account = connection.execute(
            """
            SELECT account_id, account_number, balance_paise, first_name, last_name,
                   address, email, phone_number
            FROM accounts
            """
        ).fetchone()

    assert account["account_id"] == existing_account_id
    assert account["account_number"] == "WALT0000"
    assert account["balance_paise"] == 825
    assert account["first_name"] == ""
    assert account["last_name"] == ""
    assert account["address"] == ""
    assert account["email"] == ""
    assert account["phone_number"] == ""
