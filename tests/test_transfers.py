import pytest
from fastapi.testclient import TestClient


def read_balance(client: TestClient, account_number: str) -> int:
    response = client.get(f"/accounts/{account_number}/balance")
    assert response.status_code == 200
    return response.json()["balance_paise"]


def test_deposit_increases_account_balance(
    client: TestClient,
    account_factory,
) -> None:
    account_number = account_factory()

    response = client.post(
        f"/accounts/{account_number}/deposits",
        json={"amount_paise": 725},
    )

    assert response.status_code == 200
    assert response.json() == {
        "account_number": account_number,
        "deposited_paise": 725,
        "balance_paise": 725,
    }
    assert read_balance(client, account_number) == 725


def test_transfer_moves_money_between_accounts(
    client: TestClient,
    account_factory,
) -> None:
    source_number = account_factory()
    destination_number = account_factory()
    client.post(
        f"/accounts/{source_number}/deposits",
        json={"amount_paise": 1000},
    )

    response = client.post(
        "/transfers",
        json={
            "from_account_number": source_number,
            "to_account_number": destination_number,
            "amount_paise": 350,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "from_account_number": source_number,
        "to_account_number": destination_number,
        "amount_paise": 350,
        "from_balance_paise": 650,
        "to_balance_paise": 350,
    }
    assert read_balance(client, source_number) == 650
    assert read_balance(client, destination_number) == 350


def test_insufficient_funds_refuses_transfer_without_changing_balances(
    client: TestClient,
    account_factory,
) -> None:
    source_number = account_factory()
    destination_number = account_factory()
    client.post(
        f"/accounts/{source_number}/deposits",
        json={"amount_paise": 100},
    )

    response = client.post(
        "/transfers",
        json={
            "from_account_number": source_number,
            "to_account_number": destination_number,
            "amount_paise": 101,
        },
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "insufficient_funds"
    assert read_balance(client, source_number) == 100
    assert read_balance(client, destination_number) == 0


def test_transfer_rejects_non_positive_amount_without_changing_balances(
    client: TestClient,
    account_factory,
) -> None:
    source_number = account_factory()
    destination_number = account_factory()
    client.post(
        f"/accounts/{source_number}/deposits",
        json={"amount_paise": 100},
    )

    response = client.post(
        "/transfers",
        json={
            "from_account_number": source_number,
            "to_account_number": destination_number,
            "amount_paise": 0,
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert read_balance(client, source_number) == 100
    assert read_balance(client, destination_number) == 0


@pytest.mark.parametrize("amount", [0, -1, 1.5, True, "100"])
def test_deposit_rejects_non_positive_or_non_integer_amounts(
    client: TestClient,
    account_factory,
    amount: object,
) -> None:
    account_number = account_factory()

    response = client.post(
        f"/accounts/{account_number}/deposits",
        json={"amount_paise": amount},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert read_balance(client, account_number) == 0


def test_transfer_rejects_same_source_and_destination(
    client: TestClient,
    account_factory,
) -> None:
    account_number = account_factory()

    response = client.post(
        "/transfers",
        json={
            "from_account_number": account_number,
            "to_account_number": account_number,
            "amount_paise": 1,
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_transfer"
    assert read_balance(client, account_number) == 0


def test_transfer_with_missing_account_does_not_debit_source(
    client: TestClient,
    account_factory,
) -> None:
    source_number = account_factory()
    client.post(
        f"/accounts/{source_number}/deposits",
        json={"amount_paise": 100},
    )

    response = client.post(
        "/transfers",
        json={
            "from_account_number": source_number,
            "to_account_number": "WALT9999",
            "amount_paise": 50,
        },
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "account_not_found"
    assert read_balance(client, source_number) == 100
