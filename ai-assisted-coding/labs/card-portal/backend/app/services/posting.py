"""Settlement: the card network tells us an authorized purchase has settled."""
from sqlalchemy.orm import Session

from app import clock
from app.errors import Conflict
from app.models import Transaction
from app.repositories import transactions as txn_repo


def post_transaction(session: Session, txn_id: int) -> Transaction:
    txn = txn_repo.get_transaction(session, txn_id)
    if txn.status != "pending":
        raise Conflict(f"transaction {txn_id} is {txn.status}, only pending transactions can post", code="not_pending")
    txn.status = "posted"
    txn.posted_at = clock.now()
    session.commit()
    return txn
