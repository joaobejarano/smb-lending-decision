from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models
from app.db.schemas import ApplicationCreate, ApplicationRead, DecisionRead, AuditLogRead
from app.services.audit import write_audit
from app.services.decisioning import make_decision

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("", response_model=ApplicationRead)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    app = models.Application(
        business_name=payload.business_name,
        monthly_revenue=payload.monthly_revenue,
        months_in_business=payload.months_in_business,
        industry=payload.industry,
    )
    db.add(app)
    db.commit()
    db.refresh(app)

    write_audit(db, app.id, "application_created", payload.model_dump())
    db.commit()

    return app


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(application_id: str, db: Session = Depends(get_db)):
    app = db.get(models.Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.post("/{application_id}/decision", response_model=DecisionRead)
def create_decision(application_id: str, db: Session = Depends(get_db)):
    app = db.get(models.Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    d = make_decision(db, application_id)
    return d


@router.get("/{application_id}/audit", response_model=list[AuditLogRead])
def list_audit(application_id: str, db: Session = Depends(get_db)):
    app = db.get(models.Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    logs = (
        db.query(models.AuditLog)
        .filter(models.AuditLog.application_id == application_id)
        .order_by(models.AuditLog.created_at.asc())
        .all()
    )
    return logs
