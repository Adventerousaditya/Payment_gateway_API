from sqlalchemy import and_
from sqlalchemy.orm import Session

from model.customer import Customer


def get_customer(
        db: Session,
        *,
        customer_id: int
) -> type[Customer]:
    customer = (
        db.query(Customer)
        .filter(and_(Customer.customer_pid == customer_id))
        .with_for_update()
        .one()
    )

    return customer
