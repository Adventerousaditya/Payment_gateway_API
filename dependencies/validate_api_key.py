import hashlib
import hmac
import os
from datetime import datetime, timezone

from fastapi import Depends, Header, Request
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import Session

from dependencies.get_database_session import get_db
from model.api_cred import PgApiCredential
from util.api_error import api_error


async def validate_api_key(
        request: Request,
        x_api_key: str = Header(alias="X-API-KEY"),
        x_signature: str = Header(alias="X-SIGNATURE"),
        x_timestamp: str = Header(alias="X-TIMESTAMP"),
        db: Session = Depends(get_db)
):
    try:
        request_time = datetime.strptime(x_timestamp, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    except (ValueError, OSError):
        api_error(
            status_code=401,
            code="INVALID_TIMESTAMP",
            message="Invalid timestamp format"
        )
    now = datetime.now(timezone.utc)
    if abs(now - request_time).total_seconds() > int(os.getenv("REQUEST_TIMEOUT_WINDOW")):
        api_error(
            status_code=401,
            code="EXPIRED",
            message="Invalid or expired signature"
        )
    try:
        key = (
            db.query(PgApiCredential)
            .filter(
                PgApiCredential.api_key == x_api_key,
                PgApiCredential.is_active.is_(True)
            )
            .one()
        )
    except NoResultFound:
        api_error(
            status_code=401,
            code="INVALID_API_KEY",
            message="Invalid or inactive API key"
        )
    body = await request.body()
    expected_signature = hmac.new(
        key.api_secret.encode(),
        x_timestamp.encode() + b"." + body,
        hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected_signature, x_signature):
        api_error(
            status_code=401,
            code="INVALID_SIGNATURE",
            message="Invalid request signature"
        )
    key.last_used_at = datetime.now()
    db.flush()
    return key.customer_xid
