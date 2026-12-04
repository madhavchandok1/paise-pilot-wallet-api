import re
import sqlite3
import uuid

from fastapi.testclient import TestClient


def test_create_account_returns_details_and_public_account_number(
    client: TestClient,
    account_data: dict[str, str],
) -> None:
    response = client.post("/accounts", json=account_data)

    assert response.status_code == 201
    assert response.json() == {
        "account_number": "WALT0000",
        **account_data,
        "balance_paise": 0,
    }
    assert re.fullmatch(r"WALT[0-9]{4}", response.json()["account_number"])


def test_account_number_increments_for_new_accounts(
    client: TestClient,
    account_data: dict[str, str],
) -> None:
    first = client.post("/accounts", json=account_data).json()
    second = client.post("/accounts", json=account_data).json()

    assert first["account_number"] == "WALT0000"
    assert second["account_number"] == "WALT0001"


def test_account_details_can_be_read_by_account_number(
    client: TestClient,
    account_data: dict[str, str],
) -> None:
    account = client.post("/accounts", json=account_data).json()

    response = client.get(f"/accounts/{account['account_number']}")

    assert response.status_code == 200
    assert response.json() == account


def test_account_details_not_found_uses_structured_error(client: TestClient) -> None:
    response = client.get("/accounts/WALT9999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "account_not_found"


def test_account_creation_rejects_invalid_profile_data(
    client: TestClient,
    account_data: dict[str, str],
) -> None:
    invalid_account_data = {**account_data, "phone_number": "not-a-phone"}

    response = client.post("/accounts", json=invalid_account_data)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_account_creation_rejects_invalid_email(
    client: TestClient,
    account_data: dict[str, str],
) -> None:
    invalid_account_data = {**account_data, "email": "not-an-email"}

    response = client.post("/accounts", json=invalid_account_data)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_balance_lookup_uses_account_number(client: TestClient, account_data: dict[str, str]) -> None:
    account = client.post("/accounts", json=account_data).json()

    response = client.get(f"/accounts/{account['account_number']}/balance")

    assert response.status_code == 200
    assert response.json() == {
        "account_number": account["account_number"],
        "balance_paise": 0,
    }


def test_balance_lookup_returns_structured_not_found_error(client: TestClient) -> None:
    response = client.get("/accounts/WALT9999/balance")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "account_not_found",
            "message": "The requested account does not exist.",
        }
    }


def test_account_uuid_remains_the_database_primary_key(
    client: TestClient,
    account_data: dict[str, str],
    database_path,
) -> None:
    account = client.post("/accounts", json=account_data).json()
    with sqlite3.connect(database_path) as connection:
        row = connection.execute(
            "SELECT account_id, account_number FROM accounts"
        ).fetchone()
        columns = connection.execute("PRAGMA table_info(accounts)").fetchall()

    uuid.UUID(row[0])
    assert row[1] == account["account_number"]
    assert next(column for column in columns if column[1] == "account_id")[5] == 1
