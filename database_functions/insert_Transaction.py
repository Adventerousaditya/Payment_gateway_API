import logging
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session

from model.transaction import Transaction
from util.api_error import api_error
logger = logging.getLogger(__name__)

def insert_transaction(
        db: Session,
        *,
        txn_ref: str,
        card_pid: Optional[int] = None,
        parent_transaction_xid: Optional[int] = None,
        amount: Decimal,
        currency: str,
        status_xid: int,
        transaction_type_xid: int,
        debited_customer_id: int,
        credited_customer_id: int,
        created_by: int,
        user_remarks: Optional[str] = None,
        remarks: str,
        debitor_balance_after: Decimal,
        debitor_balance_currency: str,
        creditor_balance_after: Decimal,
        creditor_balance_currency: str
) -> Transaction | None:
    try:
        txn = Transaction(
            transaction_ref_id=txn_ref,
            card_xid=card_pid,
            parent_transaction_xid=parent_transaction_xid,
            transaction_amount=amount,
            transaction_currency=currency,
            transaction_status_xid=status_xid,
            transaction_type_xid=transaction_type_xid,
            debited_cust_xid=debited_customer_id,
            credited_cust_xid=credited_customer_id,
            created_by=created_by,
            system_remarks=remarks,
            debitor_balance_after=debitor_balance_after,
            debitor_balance_currency=debitor_balance_currency,
            creditor_balance_after=creditor_balance_after,
            creditor_balance_currency=creditor_balance_currency,
            user_remarks=user_remarks
        )

        db.add(txn)
        db.flush()

        return txn
    except Exception as e:
        logger.error("error inserting transaction" , e)
        api_error(
            status_code=500,
            code="TRANSACTION_INSERTION_FAILED",
            message="Failed to insert payment"
        )
