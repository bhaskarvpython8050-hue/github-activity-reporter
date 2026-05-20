from sqlalchemy.orm import Session
from app.models.transaction import Transaction, TransactionType
from app.models.account import Account
from app.schemas.transaction import TransactionCreate
from fastapi import HTTPException, status

def create_transaction(db: Session, transaction: TransactionCreate):
    # Get the account
    account = db.query(Account).filter(Account.id == transaction.account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    # Create transaction object
    db_transaction = Transaction(
        amount=transaction.amount,
        transaction_type=transaction.transaction_type,
        description=transaction.description,
        account_id=transaction.account_id,
        recipient_account_id=transaction.recipient_account_id
    )
    
    # Update account balance based on transaction type
    if transaction.transaction_type == TransactionType.DEPOSIT:
        account.balance += transaction.amount
    elif transaction.transaction_type == TransactionType.WITHDRAWAL:
        if account.balance < transaction.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient funds"
            )
        account.balance -= transaction.amount
    elif transaction.transaction_type == TransactionType.TRANSFER:
        if account.balance < transaction.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient funds"
            )
        
        if not transaction.recipient_account_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recipient account is required for transfers"
            )
        
        recipient_account = db.query(Account).filter(Account.id == transaction.recipient_account_id).first()
        if not recipient_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient account not found"
            )
        
        account.balance -= transaction.amount
        recipient_account.balance += transaction.amount
    
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

def get_transaction(db: Session, transaction_id: int):
    return db.query(Transaction).filter(Transaction.id == transaction_id).first()

def get_account_transactions(db: Session, account_id: int, skip: int = 0, limit: int = 100):
    return db.query(Transaction).filter(Transaction.account_id == account_id).offset(skip).limit(limit).all()
