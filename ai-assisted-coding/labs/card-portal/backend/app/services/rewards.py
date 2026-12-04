"""Rewards points: whole dollars of posted purchases times the category multiplier."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config
from app.models import Transaction


def points_for(category: str, amount_cents: int) -> int:
    multiplier = config.REWARDS_MULTIPLIERS.get(category, config.DEFAULT_REWARDS_MULTIPLIER)
    return (amount_cents // 100) * multiplier


def rewards_balance(session: Session, account_id: int) -> int:
    stmt = select(Transaction).where(
        Transaction.account_id == account_id,
        Transaction.kind == "purchase",
        Transaction.status == "posted",
    )
    return sum(points_for(t.category, t.amount_cents) for t in session.scalars(stmt))
