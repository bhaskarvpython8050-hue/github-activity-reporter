from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.transaction import TransactionType

class TransactionBase(BaseModel):
    amount: float
    transaction_type: TransactionType
    description: Optional[str] = None

class TransactionCreate(TransactionBase):
    account_id: int
    recipient_account_id: Optional[int] = None

class TransactionInDBBase(TransactionBase):
    id: int
    account_id: int
    recipient_account_id: Optional[int] = None
    transaction_date: datetime

    class Config:
        orm_mode = True

class Transaction(TransactionInDBBase):
    pass
