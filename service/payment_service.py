import traceback
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import Session
from datetime import datetime

from commons.payment_status_constant import PaymentStatusTypeEnum
from commons.transaction_type_constant import TransactionTypeEnum
from database_functions.check_card_details import fetch_active_card_for_update
from database_functions.generate_transaction_counter import generate_transaction_ref
from database_functions.get_customer import get_customer
from database_functions.get_original_debit_transaction import get_original_debit
from database_functions.get_total_refunds import get_total_refunds
from database_functions.insert_Transaction import insert_transaction
from schema.debit_request_and_response import DebitRequest, DebitResponse

import logging

from schema.refund_request_and_response import RefundRequest, RefundResponse
from util.api_error import api_error

logger = logging.getLogger(__name__)



class DebitService:
    @staticmethod
    def debit(db: Session,merchant_id:int ,req: DebitRequest) -> DebitResponse | None:
        try:
            card = fetch_active_card_for_update(
                db,
                card_no=req.card_no,
                cvv=req.cvv,
                expiry_month=req.expiry_month,
                expiry_year=req.expiry_year
            )

            if not card:
                api_error(
                    status_code=400,
                    code="INVALID_CARD",
                    message="Card details are invalid"
                )
            if (
                    card.expiry_year < datetime.now().year or
                    (
                            card.expiry_year == datetime.now().year and
                            card.expiry_month < datetime.now().month
                    )
            ):
                api_error(
                    status_code=400,
                    code="CARD_EXPIRED",
                    message="Card has expired"
                )

            customer_id = card.customer_xid

            customer = get_customer(
                db,
                customer_id=customer_id
            )

            try:
                merchant = get_customer(
                    db,
                    customer_id=merchant_id
                )
            except NoResultFound:
                api_error(
                    status_code=400,
                    code="MERCHANT_NOT_FOUND",
                    message="Merchant account not found"
                )
            if customer.currency != req.currency or customer.currency!=merchant.currency:
                api_error(
                    status_code=400,
                    code="CURRENCY_NOT_MATCH",
                    message="Currency does not match"
                )
            txn_ref = generate_transaction_ref(db)
            if customer.account_balance < Decimal(req.amount):
                insert_transaction(
                    db,
                    txn_ref=txn_ref,
                    card_pid=card.card_pid,
                    amount=Decimal(req.amount),
                    currency=req.currency,
                    status_xid=PaymentStatusTypeEnum.FAILED,
                    transaction_type_xid=TransactionTypeEnum.PAID,
                    debited_customer_id=customer_id,
                    credited_customer_id=merchant_id,
                    created_by=merchant_id,
                    remarks="Insufficient funds",
                    debitor_balance_after=customer.account_balance,
                    debitor_balance_currency=customer.currency,
                    creditor_balance_after=merchant.account_balance,
                    creditor_balance_currency=merchant.currency,
                    user_remarks=req.user_remarks
                )
                db.commit()
                api_error(
                    status_code=402,
                    code="INSUFFICIENT_FUNDS",
                    message="Insufficient balance to complete the transaction",
                )
            customer.account_balance -= Decimal(req.amount)
            merchant.account_balance += Decimal(req.amount)
            insert_transaction(
                db,
                txn_ref=txn_ref,
                card_pid=card.card_pid,
                amount=Decimal(req.amount),
                currency=req.currency,
                status_xid=PaymentStatusTypeEnum.SUCCESS,
                transaction_type_xid=TransactionTypeEnum.PAID,
                debited_customer_id=customer_id,
                credited_customer_id=merchant_id,
                created_by=merchant_id,
                remarks="Purchase debit",
                debitor_balance_after = customer.account_balance,
                debitor_balance_currency = customer.currency,
                creditor_balance_after = merchant.account_balance,
                creditor_balance_currency = merchant.currency,
                user_remarks=req.user_remarks
            )


            return DebitResponse(
                transaction_ref_id=txn_ref,
                amount=float(req.amount),
                currency=req.currency,
                status="SUCCESS"
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Debit failed: {e}")
            logger.error(traceback.format_exc())

            api_error(
                status_code=500,
                code="INTERNAL_ERROR",
                message="Something went wrong while processing the payment"
            )

    @staticmethod
    def refund(db: Session,merchant_id:int, req: RefundRequest) -> RefundResponse | None:
        try:
            original_debit = get_original_debit(db , txn_ref=req.transaction_ref_id)
            if original_debit.created_by != merchant_id:
                api_error(
                    status_code=403,
                    code="UNAUTHORIZED_REFUND",
                    message="Merchant not allowed to refund this transaction"
                )
            if original_debit.transaction_currency != req.currency:
                api_error(
                    status_code=400,
                    code="CURRENCY_MISMATCH",
                    message="Refund currency does not match original transaction"
                )
            refunded_so_far = get_total_refunds(db , original_debit.transaction_pid)
            remaining = original_debit.transaction_amount - refunded_so_far

            if req.amount > remaining:
                api_error(
                    status_code=400,
                    code="REFUND_LIMIT_EXCEEDED",
                    message="Refund amount exceeds remaining refundable amount",
                )
            customer = get_customer(db, customer_id=original_debit.debited_cust_xid)
            merchant = get_customer(db, customer_id=merchant_id)
            refund_txn_ref = generate_transaction_ref(db)
            if merchant.account_balance < req.amount:
                insert_transaction(
                    db,
                    txn_ref=refund_txn_ref,
                    amount=Decimal(req.amount),
                    currency=req.currency,
                    status_xid=PaymentStatusTypeEnum.FAILED,
                    transaction_type_xid=TransactionTypeEnum.REFUND,
                    parent_transaction_xid=original_debit.transaction_pid,
                    debited_customer_id=merchant.customer_pid,
                    credited_customer_id=customer.customer_pid,
                    created_by=merchant_id,
                    remarks="Insufficient funds to initiate refunds",
                    debitor_balance_after=merchant.account_balance,
                    debitor_balance_currency=merchant.currency,
                    creditor_balance_after=customer.account_balance,
                    creditor_balance_currency=customer.currency
                )
                db.commit()
                api_error(
                    status_code=402,
                    code="INSUFFICIENT_FUNDS",
                    message="Merchant has insufficient balance to process refund"
                )

            merchant.account_balance -= Decimal(req.amount)
            customer.account_balance += Decimal(req.amount)

            insert_transaction(
                db,
                txn_ref=refund_txn_ref,
                amount=Decimal(req.amount),
                currency=req.currency,
                status_xid=PaymentStatusTypeEnum.SUCCESS,
                transaction_type_xid=TransactionTypeEnum.REFUND,
                parent_transaction_xid=original_debit.transaction_pid,
                debited_customer_id=merchant.customer_pid,
                credited_customer_id=customer.customer_pid,
                created_by=merchant_id,
                remarks="REFUND",
                debitor_balance_after=merchant.account_balance,
                debitor_balance_currency=merchant.currency,
                creditor_balance_after=customer.account_balance,
                creditor_balance_currency=customer.currency
            )
            return RefundResponse(
                transaction_ref_id=refund_txn_ref,
                amount=req.amount,
                currency=req.currency,
                status="SUCCESS"
            )
        except HTTPException:
            raise

        except Exception as e:
            logger.error(f"Refund failed: {e}")
            logger.error(traceback.format_exc())
            api_error(
                status_code=500,
                code="INTERNAL_ERROR",
                message="Unable to process refund at this time"
            )