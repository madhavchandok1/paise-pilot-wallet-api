"""Account use cases that coordinate persistence and public error mapping."""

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
    """Create an account and map number exhaustion to an API domain error.

    Args:
        first_name: Account holder's first name.
        last_name: Account holder's last name.
        address: Account holder's postal address.
        email: Validated contact email.
        phone_number: Contact phone number stored as text.

    Returns:
        Account profile with generated public number and zero balance.

    Raises:
        WalletError: If the public account number range is exhausted.
    """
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
    """Read an account profile by public number.

    Args:
        account_number: Public wallet number to look up.

    Returns:
        Account profile and current paise balance.

    Raises:
        WalletError: If no account matches the supplied number.
    """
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
    """Return only the public number and balance for an account.

    Args:
        account_number: Public wallet number to look up.

    Returns:
        Account number and current balance in paise.

    Raises:
        WalletError: If no account matches the supplied number.
    """
    account = get_account_details(account_number)
    return {
        "account_number": account["account_number"],
        "balance_paise": account["balance_paise"],
    }

