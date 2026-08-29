from sqlalchemy.orm import Session
from sqlalchemy import func
from models import LedgerEntry

def calculate_true_balance(db: Session, account_id: int) -> int:
    """
    Calculates the true balance of an account by summing all its ledger entries.
    This is the source of truth, used for reconciliation.
    """
    result = db.query(func.sum(LedgerEntry.amount)).filter(LedgerEntry.account_id == account_id).scalar()
    return result or 0
