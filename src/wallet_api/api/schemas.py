"""Validated request and response models published in the OpenAPI schema."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictInt


class HealthResponse(BaseModel):
    """Liveness and SQLite readiness details returned by ``GET /health``."""

    status: Literal["ok", "degraded"] = Field(
        description="Overall service status. Degraded responses use HTTP 503."
    )
    service: str = Field(description="Stable service identifier.")
    version: str = Field(description="Application version.")
    environment: str = Field(description="Environment label from APP_ENV.")
    uptime_seconds: int = Field(ge=0, description="Whole seconds since process startup.")
    database_status: Literal["ok", "unavailable"] = Field(
        description="Read-only readiness check for the account schema in SQLite."
    )


class ValidationIssue(BaseModel):
    """One field-level validation error."""

    field: str = Field(description="Dotted request field path that failed validation.")
    message: str = Field(description="Human-readable validation reason.")


class ApiErrorBody(BaseModel):
    """Error code, message, and optional validation details."""

    code: str = Field(description="Stable machine-readable error code.")
    message: str = Field(description="Human-readable error summary.")
    details: list[ValidationIssue] | None = Field(
        default=None,
        description="Field-level errors included for invalid request data.",
    )


class ApiErrorResponse(BaseModel):
    """Standard error envelope returned by the API."""

    error: ApiErrorBody


class AccountResponse(BaseModel):
    """Public account profile and current balance."""

    model_config = ConfigDict(extra="forbid")

    account_number: str = Field(description="Public eight-character wallet number.")
    first_name: str = Field(description="Account holder's first name.")
    last_name: str = Field(description="Account holder's last name.")
    address: str = Field(description="Account holder's mailing address.")
    email: str = Field(description="Validated email address.")
    phone_number: str = Field(description="Phone number stored as text.")
    balance_paise: int = Field(description="Current balance as an integer number of paise.")


class AccountCreateRequest(BaseModel):
    """Customer profile required to create a wallet account."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    first_name: str = Field(
        min_length=1,
        max_length=80,
        description="Customer's first name.",
        examples=["Madhav"],
    )
    last_name: str = Field(
        min_length=1,
        max_length=80,
        description="Customer's last name.",
        examples=["Chandok"],
    )
    address: str = Field(
        min_length=1,
        max_length=300,
        description="Customer's mailing address.",
        examples=["42 Example Street, New Delhi"],
    )
    email: EmailStr = Field(
        description="A valid contact email address.",
        examples=["madhav@example.com"],
    )
    phone_number: str = Field(
        min_length=7,
        max_length=20,
        pattern=r"^\+?[0-9][0-9 ()-]{5,19}$",
        description="Phone number kept as text to preserve country codes and leading zeros.",
        examples=["+919876543210"],
    )


class BalanceResponse(BaseModel):
    """Account number and current integer balance in paise."""

    model_config = ConfigDict(extra="forbid")

    account_number: str = Field(description="Public eight-character wallet number.")
    balance_paise: int = Field(description="Current balance as an integer number of paise.")


class DepositRequest(BaseModel):
    """Positive integer amount to add to an account, in paise."""

    model_config = ConfigDict(extra="forbid")

    amount_paise: Annotated[
        StrictInt,
        Field(
            gt=0,
            le=2**63 - 1,
            description="Positive whole number of paise; decimal amounts are rejected.",
            examples=[725],
        ),
    ]


class DepositResponse(BaseModel):
    """Deposit amount and resulting account balance."""

    model_config = ConfigDict(extra="forbid")

    account_number: str = Field(description="Public eight-character wallet number.")
    deposited_paise: int = Field(description="Amount deposited, in paise.")
    balance_paise: int = Field(description="Balance after the deposit, in paise.")


class TransferRequest(BaseModel):
    """Positive integer transfer between two distinct wallet accounts."""

    model_config = ConfigDict(extra="forbid")

    from_account_number: str = Field(
        pattern=r"^WALT[0-9]{4}$",
        description="Public account number to debit.",
        examples=["WALT0000"],
    )
    to_account_number: str = Field(
        pattern=r"^WALT[0-9]{4}$",
        description="Different public account number to credit.",
        examples=["WALT0001"],
    )
    amount_paise: Annotated[
        StrictInt,
        Field(
            gt=0,
            le=2**63 - 1,
            description="Positive whole number of paise; decimal amounts are rejected.",
            examples=[300],
        ),
    ]


class TransferResponse(BaseModel):
    """Transfer amount and both resulting balances."""

    model_config = ConfigDict(extra="forbid")

    from_account_number: str = Field(description="Public source account number.")
    to_account_number: str = Field(description="Public destination account number.")
    amount_paise: int = Field(description="Amount transferred, in paise.")
    from_balance_paise: int = Field(description="Source balance after the transfer.")
    to_balance_paise: int = Field(description="Destination balance after the transfer.")
