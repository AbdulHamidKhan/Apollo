from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    account = relationship("Account", back_populates="user", uselist=False)

class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    # balance_cache is in PAISA (integer). It is just a cache.
    # The true balance is SUM(ledger_entries.amount).
    balance_cache = Column(Integer, default=0)

    user = relationship("User", back_populates="account")
    ledger_entries = relationship("LedgerEntry", back_populates="account")

class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"))
    # Signed integer paisa: negative=debit, positive=credit
    amount = Column(Integer)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    account = relationship("Account", back_populates="ledger_entries")
    transaction = relationship("Transaction", back_populates="ledger_entries")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String) # 'transfer' or 'request'
    status = Column(String) # 'pending', 'completed', 'failed', 'declined'
    from_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    to_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    amount = Column(Integer)
    idempotency_key = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    ledger_entries = relationship("LedgerEntry", back_populates="transaction")

class MoneyRequest(Base):
    __tablename__ = "money_requests"

    id = Column(Integer, primary_key=True, index=True)
    requester_id = Column(Integer, ForeignKey("users.id"))
    payer_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Integer)
    status = Column(String) # 'pending', 'accepted', 'declined'
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    requester = relationship("User", foreign_keys=[requester_id])
    payer = relationship("User", foreign_keys=[payer_id])
