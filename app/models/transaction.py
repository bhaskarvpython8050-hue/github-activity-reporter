from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class TransactionType(str, enum.Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float)
    transaction_type = Column(Enum(TransactionType))
    description = Column(String)
    account_id = Column(Integer, ForeignKey("accounts.id"))
    recipient_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    transaction_date = Column(DateTime(timezone=True), server_default=func.now())

    account = relationship("Account", foreign_keys=[account_id], back_populates="transactions")
    recipient_account = relationship("Account", foreign_keys=[recipient_account_id])
