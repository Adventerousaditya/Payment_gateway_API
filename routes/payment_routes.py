import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from dependencies.get_database_session import get_db
from dependencies.validate_api_key import validate_api_key
from schema.debit_request_and_response import DebitRequest, DebitResponse
from schema.refund_request_and_response import RefundRequest, RefundResponse
from service.payment_service import DebitService

router = APIRouter(prefix="/payment")
logger = logging.getLogger(__name__)


@router.post("/debit", response_model=DebitResponse)
def debit(req: DebitRequest, merchant_id=Depends(validate_api_key), db: Session = Depends(get_db)):
    print("DEBIT REQUEST : \n", req, "\n", datetime.now)
    result = DebitService.debit(db, merchant_id, req)
    print("DEBIT RESPONSE : \n", result, "\n", datetime.now)
    return result


@router.post("/refund", response_model=RefundResponse)
def refund(req: RefundRequest, merchant_id=Depends(validate_api_key), db: Session = Depends(get_db)):
    print("REFUND REQUEST", req, datetime.now)
    result = DebitService.refund(db, merchant_id, req)
    print("REFUND RESPONSE", result, datetime.now)
    return result
