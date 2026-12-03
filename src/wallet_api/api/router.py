"""Compose health, account, and transfer routers under the API application."""

from fastapi import APIRouter

from wallet_api.api.routes.accounts import router as accounts_router
from wallet_api.api.routes.health import router as health_router
from wallet_api.api.routes.transfers import router as transfers_router

api_router = APIRouter()
api_router.include_router(accounts_router)
api_router.include_router(health_router)
api_router.include_router(transfers_router)
