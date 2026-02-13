from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class ApplicationCreate(BaseModel):
    business_name: str
    monthly_revenue: int = Field(ge=0)
    months_in_business: int = Field(ge=0)
    industry: Optional[str] = None


class ApplicationRead(BaseModel):
    id: str
    business_name: str
    monthly_revenue: int
    months_in_business: int
    industry: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class BankTransaction(BaseModel):
    date: str  # ISO date string (e.g. "2026-02-10")
    amount: float  # positive=inflow, negative=outflow


class BankWebhookPayload(BaseModel):
    event_id: str
    application_id: str
    transactions: List[BankTransaction]


class CashflowSummaryRead(BaseModel):
    inflow_30d: float
    outflow_30d: float
    volatility_score: float
    updated_at: datetime

    class Config:
        from_attributes = True


class DecisionRead(BaseModel):
    id: str
    application_id: str
    decision: str
    limit_suggested: float
    reasons: list
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogRead(BaseModel):
    id: str
    application_id: str
    action: str
    meta: dict
    created_at: datetime

    class Config:
        from_attributes = True
