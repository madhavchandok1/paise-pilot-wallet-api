from fastapi import APIRouter, status

from wallet_api.api.schemas import (
    AccountCreateRequest,
    AccountResponse,
    BalanceResponse,
    DepositRequest,
    DepositResponse,
)
from wallet_api.services.accounts import create_account, get_account_details, get_balance
from wallet_api.services.money import deposit

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account_route(request: AccountCreateRequest) -> AccountResponse:
    return AccountResponse(
        **create_account(
            first_name=request.first_name,
            last_name=request.last_name,
            address=request.address,
            email=str(request.email),
            phone_number=request.phone_number,
        )
    )


@router.get("/{account_number}", response_model=AccountResponse)
def get_account_details_route(account_number: str) -> AccountResponse:
    return AccountResponse(**get_account_details(account_number))


@router.get("/{account_number}/balance", response_model=BalanceResponse)
def get_balance_route(account_number: str) -> BalanceResponse:
    return BalanceResponse(**get_balance(account_number))


@router.post("/{account_number}/deposits", response_model=DepositResponse)
def deposit_route(account_number: str, request: DepositRequest) -> DepositResponse:
    return DepositResponse(**deposit(account_number, request.amount_paise))
