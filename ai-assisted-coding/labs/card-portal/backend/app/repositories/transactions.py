"""Queries over the transactions table. Sums return integer cents (0 when there are no rows)."""
from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.errors import NotFound
from app.models import Transaction


def get_transaction(session: Session, txn_id: int) -> Transaction:
    txn = session.get(Transaction, txn_id)
    if txn is None:
        raise NotFound(f"transaction {txn_id} not found")
    return txn


def find_by_auth_id(session: Session, auth_id: str) -> Optional[Transaction]:
    stmt = select(Transaction).where(Transaction.auth_id == auth_id)
    return session.scalars(stmt).first()


def find_by_idempotency_key(session: Session, key: str, status: Optional[str] = None) -> Optional[Transaction]:
    stmt = select(Transaction).where(Transaction.idempotency_key == key)
    if status is not None:
        stmt = stmt.where(Transaction.status == status)
    return session.scalars(stmt).first()


def sum_posted(session: Session, account_id: int) -> int:
    stmt = select(func.coalesce(func.sum(Transaction.amount_cents), 0)).where(
        Transaction.account_id == account_id, Transaction.status == "posted"
    )
    return int(session.scalar(stmt))


def sum_pending_purchases(session: Session, account_id: int) -> int:
    stmt = select(func.coalesce(func.sum(Transaction.amount_cents), 0)).where(
        Transaction.account_id == account_id,
        Transaction.status == "pending",
        Transaction.kind == "purchase",
    )
    return int(session.scalar(stmt))


def refunded_total(session: Session, original_txn_id: int) -> int:
    """Total already refunded against a purchase, as a positive number of cents."""
    stmt = select(func.coalesce(func.sum(Transaction.amount_cents), 0)).where(
        Transaction.original_txn_id == original_txn_id,
        Transaction.kind == "refund",
        Transaction.status == "posted",
    )
    return -int(session.scalar(stmt))


def posted_between(session: Session, account_id: int, start: datetime, end_exclusive: datetime) -> List[Transaction]:
    stmt = (
        select(Transaction)
        .where(
            Transaction.account_id == account_id,
            Transaction.status == "posted",
            Transaction.posted_at >= start,
            Transaction.posted_at < end_exclusive,
        )
        .order_by(Transaction.posted_at, Transaction.id)
    )
    return list(session.scalars(stmt))


def search(
    session: Session,
    account_id: int,
    status: Optional[str],
    query: Optional[str],
    offset: int,
    limit: int,
) -> Tuple[List[Transaction], int]:
    """Newest first. Returns (page of rows, total rows matching the filters)."""
    conditions = [Transaction.account_id == account_id]
    if status:
        conditions.append(Transaction.status == status)
    if query:
        like = f"%{query.lower()}%"
        conditions.append(or_(func.lower(Transaction.merchant).like(like), Transaction.category == query.lower()))
    total = int(session.scalar(select(func.count()).select_from(Transaction).where(*conditions)))
    stmt = (
        select(Transaction)
        .where(*conditions)
        .order_by(Transaction.created_at.desc(), Transaction.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(session.scalars(stmt)), total
