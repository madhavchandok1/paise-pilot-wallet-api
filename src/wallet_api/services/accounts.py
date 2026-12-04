from wallet_api.db.accounts import create_account as insert_account
from wallet_api.db.accounts import get_account
from wallet_api.db.database import transaction
from wallet_api.services.errors import WalletError


def create_account() -> dict[str, str | int]:
    with transaction() as connection:
        account = insert_account(connection)
    return {
        "account_id": account["account_id"],
        "balance_paise": account["balance_paise"],
    }


def get_balance(account_id: str) -> dict[str, str | int]:
    with transaction() as connection:
        account = get_account(connection, account_id)
    if account is None:
        raise WalletError(
            status_code=404,
            code="account_not_found",
            message="The requested account does not exist.",
        )
    return {
        "account_id": account["account_id"],
        "balance_paise": account["balance_paise"],
    }
