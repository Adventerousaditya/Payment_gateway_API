from sqlalchemy import Column, Integer, Numeric, String

from database import Base


class Customer(Base):
    __tablename__ = "m_pg_customer"

    customer_pid = Column(Integer, primary_key=True)
    account_balance = Column(Numeric(10, 2))
    currency = Column(String)
