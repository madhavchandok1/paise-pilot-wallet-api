"""HTTP operations for account creation, details, balances, and deposits."""

from typing import Annotated

from fastapi import APIRouter, Path, status

from wallet_api.api.schemas import (
    AccountCreateRequest,
    AccountResponse,
    ApiErrorResponse,
    BalanceResponse,
    DepositRequest,
    DepositResponse,
)
from wallet_api.services.accounts import create_account, get_account_details, get_balance
from wallet_api.services.money import deposit

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post(
    "",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a wallet account",
    description=(
        "Create an account with a first name, last name, postal address, valid email, "
        "and phone number. The service assigns the next public `WALT####` number. "
        "Amounts are stored as integer paise; a new account starts with a zero balance."
    ),
    response_description="The created account profile and its public number.",
    responses={
        422: {
            "model": ApiErrorResponse,
            "description": "One or more profile fields are invalid.",
        },
        503: {
            "model": ApiErrorResponse,
            "description": "No public account numbers remain.",
        },
    },
)
def create_account_route(request: AccountCreateRequest) -> AccountResponse:
    """Create an account from a validated customer profile.

    Args:
        request: Customer name, address, email, and phone number.

    Returns:
        The new public account number, profile, and zero balance.
    """
    return AccountResponse(
        **create_account(
            first_name=request.first_name,
            last_name=request.last_name,
            address=request.address,
            email=str(request.email),
            phone_number=request.phone_number,
        )
    )


@router.get(
    "/{account_number}",
    response_model=AccountResponse,
    summary="Get account details",
    description=(
        "Look up an account by its public eight-character number, such as `WALT0000`. "
        "The response contains the account profile and current balance."
    ),
    response_description="The requested account profile and balance.",
    responses={
        404: {
            "model": ApiErrorResponse,
            "description": "No account exists with this public number.",
        }
    },
)
def get_account_details_route(
    account_number: Annotated[
        str,
        Path(description="Public eight-character wallet number, such as WALT0000."),
    ],
) -> AccountResponse:
    """Return profile details for one public account number.

    Args:
        account_number: Eight-character public account number.

    Returns:
        The account profile and current balance.
    """
    return AccountResponse(**get_account_details(account_number))


@router.get(
    "/{account_number}/balance",
    response_model=BalanceResponse,
    summary="Get account balance",
    description="Read the current balance for an account, in integer paise.",
    response_description="The account number and its current balance.",
    responses={
        404: {
            "model": ApiErrorResponse,
            "description": "No account exists with this public number.",
        }
    },
)
def get_balance_route(
    account_number: Annotated[
        str,
        Path(description="Public eight-character wallet number, such as WALT0000."),
    ],
) -> BalanceResponse:
    """Return the current balance for an account.

    Args:
        account_number: Eight-character public account number.

    Returns:
        The account number and current balance in paise.
    """
    return BalanceResponse(**get_balance(account_number))


@router.post(
    "/{account_number}/deposits",
    response_model=DepositResponse,
    summary="Deposit funds",
    description=(
        "Add a positive integer amount of paise to an existing account. "
        "The balance update is committed atomically."
    ),
    response_description="The deposit amount and resulting balance.",
    responses={
        404: {
            "model": ApiErrorResponse,
            "description": "No account exists with this public number.",
        },
        422: {
            "model": ApiErrorResponse,
            "description": "The amount is invalid or the balance limit would be exceeded.",
        },
    },
)
def deposit_route(
    account_number: Annotated[
        str,
        Path(description="Public eight-character wallet number to credit."),
    ],
    request: DepositRequest,
) -> DepositResponse:
    """Deposit a positive integer amount into an account.

    Args:
        account_number: Eight-character public account number.
        request: Deposit amount in paise.

    Returns:
        The deposited amount and updated account balance.
    """
    return DepositResponse(**deposit(account_number, request.amount_paise))
