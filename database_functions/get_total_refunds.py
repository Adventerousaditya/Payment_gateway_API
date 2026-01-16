from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from commons.payment_status_constant import PaymentStatusTypeEnum
from commons.transaction_type_constant import TransactionTypeEnum
from model.transaction import Transaction


def get_total_refunds(db: Session, txn_pid: int):
    total_refunds = (
        db.query(func.coalesce(func.sum(Transaction.transaction_amount), 0))
        .filter(
            Transaction.parent_transaction_xid == txn_pid,
            Transaction.transaction_type_xid == TransactionTypeEnum.REFUND,
            Transaction.transaction_status_xid == PaymentStatusTypeEnum.SUCCESS
        )
        .scalar()
    )
    return Decimal(total_refunds)
