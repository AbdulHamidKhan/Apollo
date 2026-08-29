from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import schemas, auth
from models import User
from database import get_db
from services.transfer_service import execute_transfer

router = APIRouter()

@router.post("/transfer", response_model=schemas.TransactionResponse)
def send_money(
    transfer_req: schemas.TransferRequest, 
    current_user: User = Depends(auth.get_current_user), 
    db: Session = Depends(get_db)
):
    return execute_transfer(
        db=db,
        sender_id=current_user.id,
        receiver_phone_or_email=transfer_req.to_phone_or_username,
        amount=transfer_req.amount,
        idempotency_key=transfer_req.idempotency_key
    )
