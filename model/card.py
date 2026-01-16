from sqlalchemy import Column, Integer, String, Boolean, ForeignKey

from database import Base


class CardDetails(Base):
    __tablename__ = "m_pg_card_details"

    card_pid = Column(Integer, primary_key=True)
    customer_xid = Column(Integer , ForeignKey("m_pg_customer.customer_pid"))
    card_no = Column(String)
    cvv = Column(String)
    expiry_month = Column(Integer)
    expiry_year = Column(Integer)
    is_active = Column(Boolean, default=True)
