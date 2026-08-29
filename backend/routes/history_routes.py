from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
import schemas, auth
from models import User, Transaction, Account
from database import get_db

router = APIRouter()

@router.get("/history", response_model=schemas.PaginatedTransactionResponse)
def get_history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(auth.get_current_user), 
    db: Session = Depends(get_db)
):
    account = db.query(Account).filter(Account.user_id == current_user.id).first()
    if not account:
        return {"items": [], "total": 0, "limit": limit, "offset": offset}
        
    query = db.query(Transaction).filter(
        or_(
            Transaction.from_account_id == account.id,
            Transaction.to_account_id == account.id
        )
    )
    
    total = query.count()
    items = query.order_by(Transaction.id.desc()).offset(offset).limit(limit).all()
    
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset
    }
