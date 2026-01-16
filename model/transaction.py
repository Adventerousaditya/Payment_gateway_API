from datetime import datetime

from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey

from database import Base


class Transaction(Base):
    __tablename__ = "t_pg_transaction"

    transaction_pid = Column(Integer, primary_key=True)
    transaction_ref_id = Column(String)
    card_xid = Column(Integer, ForeignKey("m_pg_card_details.card_pid") , nullable=True)
    parent_transaction_xid = Column(Integer , ForeignKey("t_pg_transaction.transaction_pid"))
    transaction_amount = Column(Numeric(10, 2))
    transaction_currency = Column(String)
    transaction_status_xid = Column(Integer)
    transaction_type_xid = Column(Integer)
    debited_cust_xid = Column(Integer , ForeignKey("m_pg_customer.customer_pid"))
    credited_cust_xid = Column(Integer , ForeignKey("m_pg_customer.customer_pid"))

    debitor_balance_after = Column(Numeric(10, 2))
    debitor_balance_currency = Column(String)
    creditor_balance_after = Column(Numeric(10, 2))
    creditor_balance_currency = Column(String)

    created_date = Column(DateTime, default=datetime.now())
    created_by = Column(Integer , ForeignKey("m_pg_customer.customer_pid"))
    system_remarks = Column(String)
    user_remarks = Column(String)
