import json
from fastapi import APIRouter, Depends, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import verify_webhook_signature
from app.db.session import get_db
from app.db import models
from app.services.audit import write_audit
from app.services.cashflow import process_bank_event

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/bank-transactions")
async def bank_transactions_webhook(request: Request, db: Session = Depends(get_db)):
    raw_body = await request.body()

    timestamp = request.headers.get("X-Timestamp")
    signature = request.headers.get("X-Signature")
    verify_webhook_signature(timestamp, signature, raw_body)

    payload = json.loads(raw_body.decode("utf-8"))
    event_id = payload.get("event_id")
    application_id = payload.get("application_id")

    if not event_id or not application_id:
        return {"status": "error", "detail": "event_id and application_id are required"}

    # Insert event (idempotency via unique constraint on event_id)
    event = models.BankEvent(event_id=event_id, application_id=application_id, payload=payload)
    db.add(event)

    try:
        db.commit()
        db.refresh(event)
    except IntegrityError:
        db.rollback()
        return {"status": "duplicate", "event_id": event_id}

    write_audit(db, application_id, "webhook_received", {"event_id": event_id})
    db.commit()

    # Process immediately in-process (simple MVP). In production, push to a queue.
    process_bank_event(db, event.id)

    return {"status": "ok", "event_id": event_id}
