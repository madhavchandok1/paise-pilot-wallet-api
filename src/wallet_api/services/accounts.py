from wallet_api.db.accounts import AccountNumberExhaustedError
from wallet_api.db.accounts import create_account as insert_account
from wallet_api.db.accounts import get_account
from wallet_api.db.database import transaction
from wallet_api.services.errors import WalletError


def create_account(
    *,
    first_name: str,
    last_name: str,
    address: str,
    email: str,
    phone_number: str,
) -> dict[str, str | int]:
    try:
        with transaction(immediate=True) as connection:
            account = insert_account(
                connection,
                first_name=first_name,
                last_name=last_name,
                address=address,
                email=email,
                phone_number=phone_number,
            )
    except AccountNumberExhaustedError as error:
        raise WalletError(
            status_code=503,
            code="account_numbers_exhausted",
            message="No public account numbers are currently available.",
        ) from error
    return {
        "account_number": account["account_number"],
        "first_name": account["first_name"],
        "last_name": account["last_name"],
        "address": account["address"],
        "email": account["email"],
        "phone_number": account["phone_number"],
        "balance_paise": account["balance_paise"],
    }


def get_account_details(account_number: str) -> dict[str, str | int]:
    with transaction() as connection:
        account = get_account(connection, account_number)
    if account is None:
        raise WalletError(
            status_code=404,
            code="account_not_found",
            message="The requested account does not exist.",
        )
    return {
        "account_number": account["account_number"],
        "first_name": account["first_name"],
        "last_name": account["last_name"],
        "address": account["address"],
        "email": account["email"],
        "phone_number": account["phone_number"],
        "balance_paise": account["balance_paise"],
    }


def get_balance(account_number: str) -> dict[str, str | int]:
    account = get_account_details(account_number)
    return {
        "account_number": account["account_number"],
        "balance_paise": account["balance_paise"],
    }
