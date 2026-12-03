"""Health and dependency-readiness endpoint."""

import sqlite3
from contextlib import closing
from time import monotonic
from urllib.parse import quote

from fastapi import APIRouter, Response, status

from wallet_api.api.schemas import HealthResponse
from wallet_api.core.config import (
    SERVICE_NAME,
    SERVICE_VERSION,
    get_database_path,
    get_environment,
)

router = APIRouter()
STARTED_AT = monotonic()


def database_is_available() -> bool:
    """Check the required SQLite account schema without modifying the database.

    Returns:
        ``True`` when the database file and required account columns are available.
    """
    try:
        database_path = get_database_path()
        if not database_path.is_file():
            return False
        database_uri = (
            f"file:{quote(database_path.resolve().as_posix(), safe='/:')}?mode=ro"
        )
        with closing(sqlite3.connect(database_uri, uri=True, timeout=5.0)) as connection:
            connection.execute(
                """
                SELECT account_id, account_number, first_name, last_name, address,
                       email, phone_number, balance_paise
                FROM accounts LIMIT 0
                """
            ).fetchone()
    except (OSError, sqlite3.Error):
        return False
    return True


@router.get(
    "/health",
    tags=["health"],
    response_model=HealthResponse,
    summary="Check service health",
    description=(
        "Report service version, deployment environment, process uptime, and a read-only "
        "SQLite schema check. Returns HTTP 503 with `status=degraded` when the account "
        "database is unavailable. Hostnames and database paths are not exposed."
    ),
    response_description="Current process and database readiness information.",
    responses={
        503: {
            "model": HealthResponse,
            "description": "The SQLite account database is unavailable; status is degraded.",
        }
    },
)
def health_check(response: Response) -> HealthResponse:
    """Return runtime details and the current database readiness status.

    Args:
        response: FastAPI response used to set HTTP 503 when readiness fails.

    Returns:
        Service metadata and database status.
    """
    database_status = "ok" if database_is_available() else "unavailable"
    if database_status != "ok":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status="ok" if database_status == "ok" else "degraded",
        service=SERVICE_NAME,
        version=SERVICE_VERSION,
        environment=get_environment(),
        uptime_seconds=max(0, int(monotonic() - STARTED_AT)),
        database_status=database_status,
    )
