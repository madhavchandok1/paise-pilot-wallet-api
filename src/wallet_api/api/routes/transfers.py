from fastapi import APIRouter

from wallet_api.api.schemas import TransferRequest, TransferResponse
from wallet_api.services.money import transfer

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.post("", response_model=TransferResponse)
def transfer_route(request: TransferRequest) -> TransferResponse:
    return TransferResponse(
        **transfer(
            from_account_number=request.from_account_number,
            to_account_number=request.to_account_number,
            amount_paise=request.amount_paise,
        )
    )
