from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=6) # Reject weak passwords

class UserResponse(BaseModel):
    id: int
    name: str
    phone: str
    email: str
    created_at: datetime

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class AccountResponse(BaseModel):
    id: int
    user_id: int
    balance_cache: int

    class Config:
        orm_mode = True

class TransferRequest(BaseModel):
    to_phone_or_username: str
    amount: int = Field(..., gt=0)
    idempotency_key: str

class TransactionResponse(BaseModel):
    id: int
    type: str
    status: str
    from_account_id: Optional[int]
    to_account_id: Optional[int]
    amount: int
    idempotency_key: str
    created_at: datetime

    class Config:
        orm_mode = True

class MoneyRequestCreate(BaseModel):
    payer_phone_or_email: str
    amount: int = Field(..., gt=0)

class MoneyRequestResponse(BaseModel):
    id: int
    requester_id: int
    payer_id: int
    amount: int
    status: str
    created_at: datetime

    class Config:
        orm_mode = True

class PaginatedTransactionResponse(BaseModel):
    items: List[TransactionResponse]
    total: int
    limit: int
    offset: int
