"""Merchant refunds against posted purchases.

Refunds post immediately as negative transactions linked to the original purchase. Clients must
send an Idempotency-Key header: a retry with the same key returns the refund created the first
time instead of creating another one (docs/BUSINESS_RULES.md, "Refunds").
"""
from typing import Tuple

from sqlalchemy.orm import Session

from app import clock
from app.errors import Conflict, ValidationFailed
from app.models import Transaction
from app.repositories import transactions as txn_repo


def refund_transaction(
    session: Session, original_id: int, amount_cents: int, idempotency_key: str
) -> Tuple[Transaction, bool]:
    """Returns (refund, created). created is False when this was a retry of an earlier request."""
    if not idempotency_key:
        raise ValidationFailed("the Idempotency-Key header is required", code="idempotency_key_required")

    existing = txn_repo.find_by_idempotency_key(session, idempotency_key)
    if existing is not None:
        if existing.original_txn_id != original_id:
            raise Conflict("this Idempotency-Key was already used for another transaction", code="idempotency_key_reused")
        return existing, False

    original = txn_repo.get_transaction(session, original_id)
    if original.kind != "purchase" or original.status != "posted":
        raise Conflict("only posted purchases can be refunded", code="not_refundable")
    if amount_cents <= 0:
        raise ValidationFailed("amount_cents must be positive", code="invalid_amount")
    remaining = original.amount_cents - txn_repo.refunded_total(session, original.id)
    if amount_cents > remaining:
        raise ValidationFailed(
            f"refund of {amount_cents} cents exceeds the {remaining} cents still refundable",
            code="refund_exceeds_original",
        )

    now = clock.now()
    refund = Transaction(
        account_id=original.account_id,
        card_id=original.card_id,
        kind="refund",
        merchant=original.merchant,
        category=original.category,
        amount_cents=-amount_cents,
        status="posted",
        idempotency_key=idempotency_key,
        original_txn_id=original.id,
        created_at=now,
        posted_at=now,
    )
    session.add(refund)
    session.commit()
    return refund, True
