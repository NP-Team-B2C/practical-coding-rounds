from datetime import date
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Statement


def list_for_account(session: Session, account_id: int) -> List[Statement]:
    stmt = select(Statement).where(Statement.account_id == account_id).order_by(Statement.period_end.desc())
    return list(session.scalars(stmt))


def latest_for_account(session: Session, account_id: int) -> Optional[Statement]:
    stmt = select(Statement).where(Statement.account_id == account_id).order_by(Statement.period_end.desc())
    return session.scalars(stmt).first()


def find_by_period_end(session: Session, account_id: int, period_end: date) -> Optional[Statement]:
    stmt = select(Statement).where(Statement.account_id == account_id, Statement.period_end == period_end)
    return session.scalars(stmt).first()
