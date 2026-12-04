from pydantic import BaseModel, ConfigDict


class AccountResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: str
    balance_paise: int
