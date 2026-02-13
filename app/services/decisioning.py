from sqlalchemy.orm import Session

from app.db.models import Application, Decision, CashflowSummary
from app.services.audit import write_audit


def make_decision(db: Session, application_id: str) -> Decision:
    app = db.get(Application, application_id)
    if not app:
        raise ValueError("Application not found")

    reasons: list[str] = []
    limit_suggested = 0.0
    decision = "REJECTED"

    summary = db.get(CashflowSummary, application_id)

    if app.months_in_business < 6:
        reasons.append("Business has less than 6 months of operation.")
    if app.monthly_revenue < 5000:
        reasons.append("Monthly revenue is below the minimum threshold.")
    if summary is None:
        reasons.append("Missing bank transaction data (cashflow summary not available).")

    if not reasons:
        decision = "APPROVED"
        base_limit = min(app.monthly_revenue * 0.30, summary.inflow_30d * 0.15)

        if summary.volatility_score > 0.6:
            reasons.append("Cashflow volatility is high; limiting the approved amount.")
            base_limit *= 0.5
        else:
            reasons.append("Cashflow looks stable based on recent transactions.")

        limit_suggested = max(base_limit, 0.0)

    d = Decision(
        application_id=application_id,
        decision=decision,
        limit_suggested=float(limit_suggested),
        reasons=reasons,
    )

    app.status = "DECIDED"
    db.add(d)
    write_audit(
        db,
        application_id,
        "decision_created",
        {"decision": decision, "limit_suggested": float(limit_suggested), "reasons": reasons},
    )
    db.commit()
    db.refresh(d)
    return d
