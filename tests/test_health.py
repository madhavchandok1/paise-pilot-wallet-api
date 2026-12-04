from fastapi.testclient import TestClient

from wallet_api.api.routes import health


def test_health_reports_runtime_and_database_status(
    client: TestClient,
    monkeypatch,
) -> None:
    monkeypatch.setenv("APP_ENV", "test")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["X-Request-ID"]
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "small-wallet-api"
    assert body["version"] == "0.1.0"
    assert body["environment"] == "test"
    assert isinstance(body["uptime_seconds"], int)
    assert body["uptime_seconds"] >= 0
    assert body["database_status"] == "ok"


def test_health_returns_service_unavailable_when_database_is_down(
    client: TestClient,
    monkeypatch,
) -> None:
    monkeypatch.setattr(health, "database_is_available", lambda: False)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
    assert response.json()["database_status"] == "unavailable"


def test_health_does_not_create_a_missing_database_file(
    client: TestClient,
    monkeypatch,
    tmp_path,
) -> None:
    missing_database = tmp_path / "missing.sqlite3"
    monkeypatch.setenv("WALLET_DATABASE_PATH", str(missing_database))

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["database_status"] == "unavailable"
    assert not missing_database.exists()
