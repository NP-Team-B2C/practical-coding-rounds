"""Endpoints the card network calls. In production these sit behind the network gateway."""
from fastapi import APIRouter

from app.api.deps import SessionDep
from app.schemas import AuthorizationIn, AuthorizationOut, TransactionOut
from app.services.authorization import AuthRequest, authorize
from app.services.posting import post_transaction

router = APIRouter(tags=["network"])


@router.post("/authorizations", response_model=AuthorizationOut)
def create_authorization(body: AuthorizationIn, session: SessionDep):
    result = authorize(session, AuthRequest(**body.model_dump()))
    return AuthorizationOut(
        approved=result.approved,
        reason=result.reason,
        transaction=TransactionOut.model_validate(result.transaction),
    )


@router.post("/transactions/{txn_id}/post", response_model=TransactionOut)
def settle(txn_id: int, session: SessionDep):
    return post_transaction(session, txn_id)
