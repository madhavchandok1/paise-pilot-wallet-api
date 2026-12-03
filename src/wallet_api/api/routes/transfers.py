"""HTTP operation for transferring funds between wallet accounts."""

from fastapi import APIRouter

from wallet_api.api.schemas import ApiErrorResponse, TransferRequest, TransferResponse
from wallet_api.services.money import transfer

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.post(
    "",
    response_model=TransferResponse,
    summary="Transfer funds between accounts",
    description=(
        "Transfer a positive integer amount of paise between two different existing "
        "accounts. Both balance updates occur in one SQLite transaction. Transfers "
        "that would overdraw the source account are refused without changing either balance."
    ),
    response_description="The transfer amount and both resulting balances.",
    responses={
        404: {
            "model": ApiErrorResponse,
            "description": "The source or destination account does not exist.",
        },
        409: {
            "model": ApiErrorResponse,
            "description": "The source account has insufficient funds.",
        },
        422: {
            "model": ApiErrorResponse,
            "description": "The amount or account numbers are invalid, or both accounts are the same.",
        },
    },
)
def transfer_route(request: TransferRequest) -> TransferResponse:
    """Transfer funds atomically between two public account numbers.

    Args:
        request: Source, destination, and positive amount in paise.

    Returns:
        The transfer details and balances after the transfer.
    """
    return TransferResponse(
        **transfer(
            from_account_number=request.from_account_number,
            to_account_number=request.to_account_number,
            amount_paise=request.amount_paise,
        )
    )
