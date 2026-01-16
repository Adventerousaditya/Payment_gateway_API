import logging

from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import Session

from commons.payment_status_constant import PaymentStatusTypeEnum
from commons.transaction_type_constant import TransactionTypeEnum
from model.transaction import Transaction
from util.api_error import api_error

logger = logging.getLogger(__name__)


def get_original_debit(db: Session, txn_ref: str):
    try:
        original_transaction = (db.query(Transaction)
                                .filter(
            Transaction.transaction_ref_id == txn_ref,
            Transaction.transaction_type_xid == TransactionTypeEnum.PAID,
            Transaction.transaction_status_xid == PaymentStatusTypeEnum.SUCCESS
        ).with_for_update()
                                .one()
                                )
        return original_transaction
    except NoResultFound:
        logger.error(f"Transaction with id {txn_ref} not found")
        api_error(
            status_code=404,
            code="ORIGINAL_TRANSACTION_NOT_FOUND",
            message="Original purchase transaction not found"
        )
