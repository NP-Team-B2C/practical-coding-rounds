from datetime import date, datetime
from typing import List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Payment


def list_for_account(session: Session, account_id: int) -> List[Payment]:
    stmt = select(Payment).where(Payment.account_id == account_id).order_by(Payment.scheduled_for, Payment.id)
    return list(session.scalars(stmt))


def completed_total(session: Session, account_id: int) -> int:
    stmt = select(func.coalesce(func.sum(Payment.amount_cents), 0)).where(
        Payment.account_id == account_id, Payment.status == "completed"
    )
    return int(session.scalar(stmt))


def completed_between(session: Session, account_id: int, start: datetime, end_exclusive: datetime) -> int:
    stmt = select(func.coalesce(func.sum(Payment.amount_cents), 0)).where(
        Payment.account_id == account_id,
        Payment.status == "completed",
        Payment.completed_at >= start,
        Payment.completed_at < end_exclusive,
    )
    return int(session.scalar(stmt))


def due_on_or_before(session: Session, day: date) -> List[Payment]:
    stmt = select(Payment).where(Payment.status == "scheduled", Payment.scheduled_for <= day).order_by(Payment.id)
    return list(session.scalars(stmt))
