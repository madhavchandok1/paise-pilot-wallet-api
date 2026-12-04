"""Deposit and transfer use cases with atomic balance updates."""

from wallet_api.db.accounts import get_account, set_balance, update_balance
from wallet_api.db.database import transaction
from wallet_api.services.errors import WalletError

MAX_BALANCE_PAISE = 2**63 - 1


def _account_not_found() -> WalletError:
    """Build the standard domain error used for missing accounts.

    Returns:
        A 404 wallet error with the public account-not-found code.
    """
    return WalletError(
        status_code=404,
        code="account_not_found",
        message="The requested account does not exist.",
    )


def deposit(account_number: str, amount_paise: int) -> dict[str, str | int]:
    """Deposit a positive paise amount into an existing account atomically.

    Args:
        account_number: Public account number to credit.
        amount_paise: Positive integer amount to deposit.

    Returns:
        Account number, deposited amount, and resulting balance.

    Raises:
        WalletError: If the account is missing or the maximum balance is exceeded.
    """
    with transaction(immediate=True) as connection:
        account = get_account(connection, account_number)
        if account is None:
            raise _account_not_found()

        current_balance = account["balance_paise"]
        if current_balance > MAX_BALANCE_PAISE - amount_paise:
            raise WalletError(
                status_code=422,
                code="balance_limit_exceeded",
                message="The deposit would exceed the maximum supported balance.",
            )

        updated_account = update_balance(
            connection,
            account["account_id"],
            amount_paise,
        )
    if updated_account is None:
        raise _account_not_found()
    return {
        "account_number": account_number,
        "deposited_paise": amount_paise,
        "balance_paise": updated_account["balance_paise"],
    }


def transfer(
    from_account_number: str,
    to_account_number: str,
    amount_paise: int,
) -> dict[str, str | int]:
    """Transfer paise between distinct accounts in one write transaction.

    Args:
        from_account_number: Public account number to debit.
        to_account_number: Public account number to credit.
        amount_paise: Positive integer amount to transfer.

    Returns:
        Transfer details and both post-transfer balances.

    Raises:
        WalletError: For identical or missing accounts, insufficient funds, or
            a destination balance that would exceed SQLite's integer limit.
    """
    if from_account_number == to_account_number:
        raise WalletError(
            status_code=422,
            code="invalid_transfer",
            message="Source and destination accounts must be different.",
        )

    with transaction(immediate=True) as connection:
        source = get_account(connection, from_account_number)
        destination = get_account(connection, to_account_number)
        if source is None or destination is None:
            raise _account_not_found()

        source_balance = source["balance_paise"]
        destination_balance = destination["balance_paise"]
        if source_balance < amount_paise:
            raise WalletError(
                status_code=409,
                code="insufficient_funds",
                message="The source account does not have enough funds.",
            )
        if destination_balance > MAX_BALANCE_PAISE - amount_paise:
            raise WalletError(
                status_code=422,
                code="balance_limit_exceeded",
                message="The transfer would exceed the destination account's maximum supported balance.",
            )

        set_balance(connection, source["account_id"], source_balance - amount_paise)
        set_balance(
            connection,
            destination["account_id"],
            destination_balance + amount_paise,
        )

    return {
        "from_account_number": from_account_number,
        "to_account_number": to_account_number,
        "amount_paise": amount_paise,
        "from_balance_paise": source_balance - amount_paise,
        "to_balance_paise": destination_balance + amount_paise,
    }

