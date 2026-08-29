from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import uuid
import schemas, auth
from models import User, MoneyRequest
from database import get_db
from services.transfer_service import execute_transfer

router = APIRouter()

@router.post("/request", response_model=schemas.MoneyRequestResponse, status_code=status.HTTP_201_CREATED)
def create_request(
    req: schemas.MoneyRequestCreate,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    payer = db.query(User).filter(
        (User.email == req.payer_phone_or_email) | (User.phone == req.payer_phone_or_email)
    ).first()
    
    if not payer:
        raise HTTPException(status_code=404, detail="Payer not found")
    if payer.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot request money from yourself")
        
    db_request = MoneyRequest(
        requester_id=current_user.id,
        payer_id=payer.id,
        amount=req.amount,
        status="pending",
        created_at=datetime.now(timezone.utc)
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

@router.post("/request/{request_id}/accept", response_model=schemas.TransactionResponse)
def accept_request(
    request_id: int,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Atomic status update to prevent double-accept
    rows_updated = db.query(MoneyRequest).filter(
        MoneyRequest.id == request_id,
        MoneyRequest.payer_id == current_user.id,
        MoneyRequest.status == "pending"
    ).update({"status": "accepted"})
    
    if rows_updated == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request not found, already processed, or unauthorized")
    
    money_req = db.query(MoneyRequest).filter(MoneyRequest.id == request_id).first()
    requester = db.query(User).filter(User.id == money_req.requester_id).first()
    
    try:
        # We reuse the core transfer logic. We generate a unique idempotency key for this accept action.
        idem_key = f"req_accept_{money_req.id}_{uuid.uuid4()}"
        tx = execute_transfer(
            db=db,
            sender_id=current_user.id,
            receiver_phone_or_email=requester.email, # email is unique, safe to use
            amount=money_req.amount,
            idempotency_key=idem_key
        )
        return tx
    except Exception as e:
        # If transfer fails (e.g. insufficient funds), we should arguably rollback the request status
        # but since execute_transfer commits on success and throws on failure, we can handle it here:
        db.rollback()
        # Reset the request back to pending
        db.query(MoneyRequest).filter(MoneyRequest.id == request_id).update({"status": "pending"})
        db.commit()
        raise e

@router.post("/request/{request_id}/decline")
def decline_request(
    request_id: int,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    rows_updated = db.query(MoneyRequest).filter(
        MoneyRequest.id == request_id,
        MoneyRequest.payer_id == current_user.id,
        MoneyRequest.status == "pending"
    ).update({"status": "declined"})
    
    if rows_updated == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request not found, already processed, or unauthorized")
        
    db.commit()
    return {"status": "declined"}
    
@router.get("/requests", response_model=list[schemas.MoneyRequestResponse])
def get_requests(current_user: User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    # Get requests where user is either payer or requester
    requests = db.query(MoneyRequest).filter(
        (MoneyRequest.payer_id == current_user.id) | (MoneyRequest.requester_id == current_user.id)
    ).order_by(MoneyRequest.created_at.desc()).all()
    return requests
