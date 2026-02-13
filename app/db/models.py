import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, DateTime, ForeignKey, JSON, Float, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _uuid() -> str:
    return str(uuid.uuid4())


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    business_name: Mapped[str] = mapped_column(String, nullable=False)
    monthly_revenue: Mapped[int] = mapped_column(Integer, nullable=False)
    months_in_business: Mapped[int] = mapped_column(Integer, nullable=False)
    industry: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, nullable=False, default="SUBMITTED")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    cashflow_summary: Mapped["CashflowSummary"] = relationship(
        back_populates="application", uselist=False, cascade="all, delete-orphan"
    )
    decisions: Mapped[list["Decision"]] = relationship(back_populates="application")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="application")


class BankEvent(Base):
    __tablename__ = "bank_events"
    __table_args__ = (UniqueConstraint("event_id", name="uq_bank_events_event_id"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    event_id: Mapped[str] = mapped_column(String, nullable=False)
    application_id: Mapped[str] = mapped_column(String, ForeignKey("applications.id"), nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class CashflowSummary(Base):
    __tablename__ = "cashflow_summaries"

    application_id: Mapped[str] = mapped_column(String, ForeignKey("applications.id"), primary_key=True)
    inflow_30d: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    outflow_30d: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    volatility_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    application: Mapped[Application] = relationship(back_populates="cashflow_summary")


class Decision(Base):
    __tablename__ = "decisions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    application_id: Mapped[str] = mapped_column(String, ForeignKey("applications.id"), nullable=False)
    decision: Mapped[str] = mapped_column(String, nullable=False)  # APPROVED / REJECTED
    limit_suggested: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    reasons: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    application: Mapped[Application] = relationship(back_populates="decisions")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    application_id: Mapped[str] = mapped_column(String, ForeignKey("applications.id"), nullable=False)
    action: Mapped[str] = mapped_column(String, nullable=False)
    meta: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    application: Mapped[Application] = relationship(back_populates="audit_logs")
