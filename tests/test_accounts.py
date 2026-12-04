import pytest
from fastapi.testclient import TestClient

from wallet_api.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("WALLET_DATABASE_PATH", str(tmp_path / "wallet.sqlite3"))
    with TestClient(app) as test_client:
        yield test_client


def test_create_account_returns_zero_balance(client: TestClient) -> None:
    response = client.post("/accounts")

    assert response.status_code == 201
    body = response.json()
    assert body["account_id"]
    assert body["balance_paise"] == 0


def test_balance_lookup_returns_account_balance(client: TestClient) -> None:
    account = client.post("/accounts").json()

    response = client.get(f"/accounts/{account['account_id']}/balance")

    assert response.status_code == 200
    assert response.json() == account


def test_balance_lookup_returns_structured_not_found_error(client: TestClient) -> None:
    response = client.get("/accounts/missing-account/balance")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "account_not_found",
            "message": "The requested account does not exist.",
        }
    }
