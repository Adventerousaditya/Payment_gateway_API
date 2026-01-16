from typing import Annotated

from pydantic import Field, BaseModel
from decimal import Decimal

AMOUNT = Annotated[Decimal, Field(gt=0)]


class RefundRequest(BaseModel):
    transaction_ref_id: str
    amount: AMOUNT
    currency: str


class RefundResponse(BaseModel):
    transaction_ref_id: str
    amount: AMOUNT
    currency: str
    status: str
