from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import timedelta, datetime, timezone
import models, schemas, auth
from database import get_db

router = APIRouter()

STARTING_BALANCE_PAISA = 10_000_000 # 100,000 Taka

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check for existing user (enforced by DB constraints as well, but good for clean error)
    existing_user = db.query(models.User).filter(
        (models.User.email == user.email) | (models.User.phone == user.phone)
    ).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or phone already registered")

    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        name=user.name, 
        email=user.email, 
        phone=user.phone, 
        password_hash=hashed_password
    )
    
    try:
        db.add(db_user)
        db.flush() # To get db_user.id
        
        # Create Account
        db_account = models.Account(user_id=db_user.id, balance_cache=STARTING_BALANCE_PAISA)
        db.add(db_account)
        db.flush() # To get db_account.id
        
        # Create initial ledger entry for the starting balance
        initial_ledger = models.LedgerEntry(
            account_id=db_account.id,
            amount=STARTING_BALANCE_PAISA,
            created_at=datetime.now(timezone.utc)
        )
        db.add(initial_ledger)
        
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Database integrity error during registration")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Form data username can be either email or phone for our app
    user = db.query(models.User).filter(
        (models.User.email == form_data.username) | (models.User.phone == form_data.username)
    ).first()
    
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email/phone or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

@router.get("/me/balance", response_model=schemas.AccountResponse)
def get_balance(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    account = db.query(models.Account).filter(models.Account.user_id == current_user.id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account
