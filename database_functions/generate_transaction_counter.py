import logging
import os

from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import Session

from model.counter import TransactionCounter
from util.api_error import api_error
logger = logging.getLogger(__name__)

def generate_transaction_ref(db: Session) -> str|None:
    try:
        counter = (
            db.query(TransactionCounter)
            .filter(TransactionCounter.counter_name == os.getenv("TRANSACTION_COUNTER_NAME"))
            .with_for_update()
            .one()
        )
        counter.counter_value += 1
        db.flush()

        txn_ref = f"{os.getenv("TRANSACTION_COUNTER_NAME")}{counter.counter_value:04d}"

        return txn_ref
    except NoResultFound:
        logger.error(f"Transaction ref counter does not exist")
        api_error(
            status_code=500,
            code="COUNTER_NOT_FOUND",
            message="Transaction counter not initialized"
        )
