from typing import Optional

from fastapi import APIRouter, Header, Response

from app.api.deps import SessionDep
from app.schemas import RefundIn, TransactionOut
from app.services.refunds import refund_transaction

router = APIRouter(tags=["refunds"])


@router.post("/transactions/{txn_id}/refunds", response_model=TransactionOut, status_code=201)
def create_refund(
    txn_id: int,
    body: RefundIn,
    session: SessionDep,
    response: Response,
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
):
    refund, created = refund_transaction(session, txn_id, body.amount_cents, idempotency_key or "")
    if not created:
        response.status_code = 200  # a retry: same refund as the first call
    return refund
