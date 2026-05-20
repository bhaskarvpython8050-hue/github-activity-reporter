from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.account import AccountType

class AccountBase(BaseModel):
    account_type: AccountType

class AccountCreate(AccountBase):
    initial_balance: float = 0.0

class AccountUpdate(BaseModel):
    account_type: Optional[AccountType] = None

class AccountInDBBase(AccountBase):
    id: int
    account_number: str
    balance: float
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class Account(AccountInDBBase):
    pass
