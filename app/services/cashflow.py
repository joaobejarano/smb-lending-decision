from datetime import datetime
from statistics import pstdev
from sqlalchemy.orm import Session

from app.db.models import CashflowSummary, BankEvent
from app.services.audit import write_audit


def compute_summary(transactions: list[dict]) -> dict:
    inflow = sum(t["amount"] for t in transactions if t["amount"] > 0)
    outflow = sum(abs(t["amount"]) for t in transactions if t["amount"] < 0)

    daily_net = {}
    for t in transactions:
        day = t["date"]
        daily_net[day] = daily_net.get(day, 0.0) + float(t["amount"])

    volatility = 0.0
    if len(daily_net) >= 2:
        volatility = float(pstdev(list(daily_net.values())))
        # normalize a bit so it's easier to interpret
        baseline = max(inflow, 1.0)
        volatility = min(volatility / baseline * 10.0, 1.0)

    return {
        "inflow_30d": float(inflow),
        "outflow_30d": float(outflow),
        "volatility_score": float(volatility),
    }


def process_bank_event(db: Session, bank_event_id: str) -> None:
    event = db.get(BankEvent, bank_event_id)
    if not event or event.processed_at is not None:
        return

    txs = event.payload.get("transactions", [])
    summary_data = compute_summary(txs)

    summary = db.get(CashflowSummary, event.application_id)
    if summary is None:
        summary = CashflowSummary(application_id=event.application_id, **summary_data)
        db.add(summary)
    else:
        summary.inflow_30d = summary_data["inflow_30d"]
        summary.outflow_30d = summary_data["outflow_30d"]
        summary.volatility_score = summary_data["volatility_score"]
        summary.updated_at = datetime.utcnow()

    event.processed_at = datetime.utcnow()
    write_audit(db, event.application_id, "cashflow_summary_updated", summary_data)
    db.commit()
