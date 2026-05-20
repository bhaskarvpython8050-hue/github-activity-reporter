from sqlalchemy.orm import Session
from app.models.account import Account, AccountType
from app.schemas.account import AccountCreate, AccountUpdate
import uuid
from fastapi import HTTPException, status

def generate_account_number():
    return f"ACC-{uuid.uuid4().hex[:8].upper()}"

def get_account(db: Session, account_id: int):
    return db.query(Account).filter(Account.id == account_id).first()

def get_account_by_number(db: Session, account_number: str):
    return db.query(Account).filter(Account.account_number == account_number).first()

def get_user_accounts(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(Account).filter(Account.user_id == user_id).offset(skip).limit(limit).all()

def create_account(db: Session, account: AccountCreate, user_id: int):
    account_number = generate_account_number()
    db_account = Account(
        account_number=account_number,
        account_type=account.account_type,
        balance=account.initial_balance,
        user_id=user_id
    )
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account

def update_account(db: Session, account_id: int, account: AccountUpdate):
    db_account = get_account(db, account_id=account_id)
    if not db_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    update_data = account.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_account, field, value)
    
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account
