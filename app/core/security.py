import hmac
import hashlib
import time
from fastapi import HTTPException

from app.core.config import settings


def compute_signature(timestamp: str, raw_body: bytes) -> str:
    msg = timestamp.encode("utf-8") + b"." + raw_body
    digest = hmac.new(settings.webhook_secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return digest


def verify_webhook_signature(timestamp: str | None, signature: str | None, raw_body: bytes) -> None:
    if not timestamp or not signature:
        raise HTTPException(status_code=401, detail="Missing webhook signature headers")

    try:
        ts_int = int(timestamp)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid timestamp")

    now = int(time.time())
    age = abs(now - ts_int)
    if age > settings.webhook_max_age_seconds:
        raise HTTPException(status_code=401, detail="Webhook timestamp too old")

    expected = compute_signature(timestamp, raw_body)
    if not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")
