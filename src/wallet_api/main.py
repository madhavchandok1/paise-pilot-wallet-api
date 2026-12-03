from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from wallet_api.api.router import api_router
from wallet_api.db.database import initialize_database


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(
    title="Small Wallet API",
    description="A small wallet service with balances represented in integer paise.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(api_router)
