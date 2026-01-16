from sqlalchemy.orm import Session
from sqlalchemy import and_

from model.card import CardDetails


def fetch_active_card_for_update(
        db: Session,
        *,
        card_no: str,
        cvv: str,
        expiry_month: int,
        expiry_year: int
)-> type[CardDetails] | None:
    card = (
        db.query(CardDetails)
        .filter(
            and_(
                CardDetails.card_no == card_no,
                CardDetails.cvv == cvv,
                CardDetails.expiry_month == expiry_month,
                CardDetails.expiry_year == expiry_year,
                CardDetails.is_active.is_(True)
            )
        )
        .with_for_update()
        .first()
    )

    return card
