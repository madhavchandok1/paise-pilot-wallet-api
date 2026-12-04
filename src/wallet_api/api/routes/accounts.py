from fastapi import APIRouter, status

from wallet_api.api.schemas import AccountResponse, DepositRequest, DepositResponse
from wallet_api.services.accounts import create_account, get_balance
from wallet_api.services.money import deposit

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account_route() -> AccountResponse:
    return AccountResponse(**create_account())


@router.get("/{account_id}/balance", response_model=AccountResponse)
def get_balance_route(account_id: str) -> AccountResponse:
    return AccountResponse(**get_balance(account_id))


@router.post("/{account_id}/deposits", response_model=DepositResponse)
def deposit_route(account_id: str, request: DepositRequest) -> DepositResponse:
    return DepositResponse(**deposit(account_id, request.amount_paise))
