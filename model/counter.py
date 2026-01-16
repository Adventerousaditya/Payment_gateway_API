from sqlalchemy import Column, Integer, String

from database import Base


class TransactionCounter(Base):
    __tablename__ = "m_pg_transaction_counter"

    counter_pid = Column(Integer, primary_key=True)
    counter_name = Column(String)
    counter_value = Column(Integer)
