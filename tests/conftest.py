from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from wallet_api.main import app


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setenv("WALLET_DATABASE_PATH", str(tmp_path / "wallet.sqlite3"))
    with TestClient(app) as test_client:
        yield test_client
