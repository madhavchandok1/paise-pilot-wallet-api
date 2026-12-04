from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictInt


class AccountResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_number: str
    first_name: str
    last_name: str
    address: str
    email: str
    phone_number: str
    balance_paise: int


class AccountCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    address: str = Field(min_length=1, max_length=300)
    email: EmailStr
    phone_number: str = Field(
        min_length=7,
        max_length=20,
        pattern=r"^\+?[0-9][0-9 ()-]{5,19}$",
    )


class BalanceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_number: str
    balance_paise: int


class DepositRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount_paise: Annotated[StrictInt, Field(gt=0, le=2**63 - 1)]


class DepositResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_number: str
    deposited_paise: int
    balance_paise: int


class TransferRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_account_number: str = Field(pattern=r"^WALT[0-9]{4}$")
    to_account_number: str = Field(pattern=r"^WALT[0-9]{4}$")
    amount_paise: Annotated[StrictInt, Field(gt=0, le=2**63 - 1)]


class TransferResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_account_number: str
    to_account_number: str
    amount_paise: int
    from_balance_paise: int
    to_balance_paise: int
