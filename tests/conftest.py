from collections.abc import Iterator
from pathlib import Path
from typing import Callable

import pytest
from fastapi.testclient import TestClient

from wallet_api.main import app


@pytest.fixture
def database_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "wallet.sqlite3"
    monkeypatch.setenv("WALLET_DATABASE_PATH", str(path))
    return path


@pytest.fixture
def account_data() -> dict[str, str]:
    return {
        "first_name": "Madhav",
        "last_name": "Chandok",
        "address": "42 Example Street, New Delhi",
        "email": "madhav@example.com",
        "phone_number": "+919876543210",
    }


@pytest.fixture
def client(database_path: Path) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def account_factory(
    client: TestClient,
    account_data: dict[str, str],
) -> Callable[[], str]:
    def create() -> str:
        response = client.post("/accounts", json=account_data)
        assert response.status_code == 201
        return response.json()["account_number"]

    return create
