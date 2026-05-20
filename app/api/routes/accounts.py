python from fastapi import APIRouter, Depends, HTTPException, status from sqlalchemy.orm import Session from typing import List from app.api.dependencies import get_db, get_current_user from app.schemas.account import Account, AccountCreate, AccountUpdate from app.services import account_service from app.models.user import User as UserModel

router = APIRouter()

@router.post("/", response_model=Account)# def create_account( account: AccountCreate, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user), ): return account_service.create_account(db=db, account=account, user_id=current_user.id)

@router.get("/", response_model=List[Account])# def read_accounts( skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user), ): accounts = account_service.get_user_accounts(db=db, user_id=current_user.id, skip=skip, limit=limit) return accounts

@router.get("/{account_id}", response_model=Account) #def read_account( account_id: int, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user), ): account = account_service.get_account(db=db, account_id=account_id) if account