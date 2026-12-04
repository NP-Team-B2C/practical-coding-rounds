from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import clock, config
from app.errors import Conflict, ValidationFailed
from app.models import Dispute, Transaction
from app.repositories import transactions as txn_repo


def open_dispute(session: Session, txn_id: int, reason: str) -> Dispute:
    txn = txn_repo.get_transaction(session, txn_id)
    if txn.kind != "purchase" or txn.status != "posted":
        raise Conflict("only posted purchases can be disputed", code="not_disputable")
    if not reason or not reason.strip():
        raise ValidationFailed("a reason is required", code="reason_required")
    age_days = (clock.today() - txn.posted_at.date()).days
    if age_days > config.DISPUTE_WINDOW_DAYS:
        raise Conflict("the dispute window for this transaction has closed", code="dispute_window_closed")
    already_open = session.scalars(
        select(Dispute).where(Dispute.transaction_id == txn.id, Dispute.status == "open")
    ).first()
    if already_open is not None:
        raise Conflict("this transaction already has an open dispute", code="dispute_exists")
    dispute = Dispute(transaction_id=txn.id, reason=reason.strip(), status="open", created_at=clock.now())
    session.add(dispute)
    session.commit()
    return dispute


def list_disputes(session: Session, account_id: int) -> List[Dispute]:
    stmt = (
        select(Dispute)
        .join(Transaction, Transaction.id == Dispute.transaction_id)
        .where(Transaction.account_id == account_id)
        .order_by(Dispute.created_at.desc(), Dispute.id.desc())
    )
    return list(session.scalars(stmt))
