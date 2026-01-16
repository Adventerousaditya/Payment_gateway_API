from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func
from database import Base


class PgApiCredential(Base):
    __tablename__ = "m_pg_api_cred"

    api_cred_pid = Column(String, primary_key=True)
    customer_xid = Column(Integer, ForeignKey("m_pg_customer.customer_pid"), nullable=False)

    api_key = Column(String, unique=True, nullable=False)
    api_secret = Column(String, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    created_date = Column(DateTime, server_default=func.now())
    created_by = Column(Integer, nullable=True)

    audit_date = Column(DateTime, nullable=True)
    audit_by = Column(Integer, nullable=True)

    last_used_at = Column(DateTime, nullable=True)