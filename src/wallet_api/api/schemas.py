from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictInt


class AccountResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: str
    balance_paise: int


class DepositRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount_paise: Annotated[StrictInt, Field(gt=0, le=2**63 - 1)]


class DepositResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: str
    deposited_paise: int
    balance_paise: int


class TransferRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_account_id: str = Field(min_length=1)
    to_account_id: str = Field(min_length=1)
    amount_paise: Annotated[StrictInt, Field(gt=0, le=2**63 - 1)]


class TransferResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_account_id: str
    to_account_id: str
    amount_paise: int
    from_balance_paise: int
    to_balance_paise: int
