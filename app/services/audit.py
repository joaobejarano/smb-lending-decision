from sqlalchemy.orm import Session
from app.db.models import AuditLog


def write_audit(db: Session, application_id: str, action: str, meta: dict) -> None:
    db.add(AuditLog(application_id=application_id, action=action, meta=meta))
