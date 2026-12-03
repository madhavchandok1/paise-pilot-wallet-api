"""FastAPI application setup, lifecycle hooks, and request instrumentation."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from time import perf_counter
from typing import Awaitable, Callable
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.responses import Response as StarletteResponse

from wallet_api.api.router import api_router
from wallet_api.core.config import SERVICE_NAME, SERVICE_VERSION, get_environment
from wallet_api.core.logging import configure_logging, logger
from wallet_api.db.database import initialize_database
from wallet_api.services.errors import WalletError


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Initialize shared application resources for the process lifetime.

    Args:
        _: FastAPI application instance supplied by the lifespan protocol.

    Yields:
        Control to the running application after logging and SQLite are ready.
    """
    configure_logging()
    logger.info(
        "application_starting",
        extra={
            "service": SERVICE_NAME,
            "version": SERVICE_VERSION,
            "environment": get_environment(),
        },
    )
    initialize_database()
    logger.info("database_initialized")
    yield
    logger.info("application_stopping")


app = FastAPI(
    title="Small Wallet API",
    description="A small wallet service with balances represented in integer paise.",
    version=SERVICE_VERSION,
    openapi_tags=[
        {"name": "health", "description": "Service liveness and database readiness."},
        {
            "name": "accounts",
            "description": "Create wallet accounts and read account profiles and balances.",
        },
        {
            "name": "transfers",
            "description": "Move funds atomically between wallet accounts.",
        },
    ],
    lifespan=lifespan,
)
app.include_router(api_router)


@app.middleware("http")
async def log_http_requests(
    request: Request,
    call_next: Callable[[Request], Awaitable[StarletteResponse]],
) -> StarletteResponse:
    """Attach a request ID and write structured request lifecycle logs.

    Args:
        request: Incoming HTTP request.
        call_next: Next ASGI middleware or route handler.

    Returns:
        The route response, including the generated ``X-Request-ID`` header.
    """
    request_id = uuid4().hex
    started_at = perf_counter()
    logger.debug(
        "http_request_started",
        extra={"request_id": request_id, "method": request.method},
    )

    try:
        response = await call_next(request)
    except Exception:
        route = request.scope.get("route")
        logger.exception(
            "http_request_failed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "route": getattr(route, "path", "unmatched"),
            },
        )
        raise

    route = request.scope.get("route")
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "http_request_completed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "route": getattr(route, "path", "unmatched"),
            "status_code": response.status_code,
            "duration_ms": round((perf_counter() - started_at) * 1000, 2),
        },
    )
    return response


@app.exception_handler(WalletError)
async def wallet_error_handler(_: Request, error: WalletError) -> JSONResponse:
    """Serialize a domain error using the API's standard error envelope.

    Args:
        _: Request that raised the domain error.
        error: Domain error with public status, code, and message.

    Returns:
        JSON response with the domain error status and payload.
    """
    return JSONResponse(
        status_code=error.status_code,
        content={"error": {"code": error.code, "message": error.message}},
    )


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(
    _: Request,
    error: RequestValidationError,
) -> JSONResponse:
    """Convert request validation details into the documented error envelope.

    Args:
        _: Request that failed Pydantic validation.
        error: FastAPI validation error containing field locations and messages.

    Returns:
        HTTP 422 JSON response with field-level validation details.
    """
    details = [
        {
            "field": ".".join(str(part) for part in item["loc"]),
            "message": item["msg"],
        }
        for item in error.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "validation_error",
                "message": "Request validation failed.",
                "details": details,
            }
        },
    )
