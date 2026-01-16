import os
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import Field, BaseModel, AfterValidator
from typing_extensions import Annotated

from luhncheck import is_luhn

def luhn_check(value: str) -> str:
    if not is_luhn(value,16):
        raise ValueError("Card no is invalid")
    return value


CardNumber = Annotated[str, Field(pattern=r"^\d{16}$"), AfterValidator(luhn_check)]
ExpiryMonth = Annotated[int, Field(ge=1, le=12)]
CVV = Annotated[str, Field(pattern=r"^\d{3}$")]
ExpiryYear = Annotated[
    int,
    Field(
        ge=datetime.now().year,
        le=datetime.now().year + int(os.getenv("CARD_VALIDITY_WINDOW"))
    )
]
Amount = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
UserRemarks = Annotated[
    Optional[str],
    Field(max_length=50)
]


class DebitRequest(BaseModel):
    card_no: CardNumber
    expiry_month: ExpiryMonth
    expiry_year: ExpiryYear
    cvv: CVV

    amount: Amount
    currency: str
    user_remarks: UserRemarks = None


class DebitResponse(BaseModel):
    transaction_ref_id: str
    amount: float
    currency: str
    status: str
