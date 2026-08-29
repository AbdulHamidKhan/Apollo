from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from models import Transaction, LedgerEntry, Account
from datetime import datetime, timezone

def execute_transfer(db: Session, sender_id: int, receiver_phone_or_email: str, amount: int, idempotency_key: str):
    """
    Core engine to execute a money transfer safely.
    Uses conditional updates instead of row locks to ensure safety with SQLite, 
    as SQLite locks the entire database and doesn't support SELECT FOR UPDATE properly.
    
    Why this is safe:
    1. Idempotency Check: Prevents the same transaction from happening twice (e.g. user double-clicked).
    2. Input Validation: Ensures amount is positive.
    3. Atomic Update (The crucial part): 
       `UPDATE accounts SET balance_cache = balance_cache - amount WHERE id = sender AND balance_cache >= amount`
       This operation is inherently atomic in the database. If two threads run this simultaneously,
       the database ensures they are serialized. If the balance drops below the required amount, 
       one of the updates will affect 0 rows, signaling insufficient funds.
    4. Single DB Transaction: Everything is wrapped in one transaction. If anything fails, it rolls back.
    """
    
    # 1. Idempotency check: see if we already processed this request
    existing_tx = db.query(Transaction).filter(Transaction.idempotency_key == idempotency_key).first()
    if existing_tx:
        # If it exists, we just return it. This handles network retries gracefully.
        return existing_tx
    
    # 2. Input validation
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")
        
    from_account = db.query(Account).filter(Account.user_id == sender_id).first()
    if not from_account:
        raise HTTPException(status_code=404, detail="Sender account not found")

    # Find the receiver
    from models import User # Local import to avoid circular dep if needed
    receiver_user = db.query(User).filter(
        (User.phone == receiver_phone_or_email) | (User.email == receiver_phone_or_email)
    ).first()
    
    if not receiver_user:
        raise HTTPException(status_code=404, detail="Receiver not found")
        
    if receiver_user.id == sender_id:
        raise HTTPException(status_code=400, detail="Cannot send money to yourself")
        
    to_account = db.query(Account).filter(Account.user_id == receiver_user.id).first()
    
    # Begin the logical transaction. We don't need a manual BEGIN in SQLAlchemy,
    # it starts automatically. We just need to ensure we only commit at the end.
    
    # 3. The Atomic Update (Debit Sender)
    # We use an UPDATE with a WHERE clause that acts as a check.
    # This avoids the read-modify-write race condition without needing true row-level locks.
    rows_updated = db.query(Account).filter(
        Account.id == from_account.id,
        Account.balance_cache >= amount
    ).update({"balance_cache": Account.balance_cache - amount})
    
    if rows_updated == 0:
        # If 0 rows were updated, it means either the account doesn't exist (we know it does)
        # OR the balance_cache was less than the amount.
        raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED, detail="Insufficient funds")

    # 4. Credit Receiver
    # Safe to just add the amount to the receiver
    db.query(Account).filter(Account.id == to_account.id).update(
        {"balance_cache": Account.balance_cache + amount}
    )
    
    # 5. Create Ledger Entries and Transaction Record
    try:
        new_tx = Transaction(
            type="transfer",
            status="completed",
            from_account_id=from_account.id,
            to_account_id=to_account.id,
            amount=amount,
            idempotency_key=idempotency_key,
            created_at=datetime.now(timezone.utc)
        )
        db.add(new_tx)
        db.flush() # Flush to get the new_tx.id
        
        debit_entry = LedgerEntry(
            account_id=from_account.id,
            amount=-amount, # Negative for debit
            transaction_id=new_tx.id,
            created_at=datetime.now(timezone.utc)
        )
        credit_entry = LedgerEntry(
            account_id=to_account.id,
            amount=amount, # Positive for credit
            transaction_id=new_tx.id,
            created_at=datetime.now(timezone.utc)
        )
        
        db.add(debit_entry)
        db.add(credit_entry)
        
        # 6. Commit everything
        db.commit()
        db.refresh(new_tx)
        return new_tx
        
    except IntegrityError:
        db.rollback()
        # This could happen if idempotency_key is inserted concurrently right at the end
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Transaction conflict")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error during transfer")
