from typing import List

from fastapi import APIRouter

from app.api.deps import SessionDep
from app.repositories import accounts as accounts_repo
from app.schemas import DisputeIn, DisputeOut
from app.services.disputes import list_disputes, open_dispute

router = APIRouter(tags=["disputes"])


@router.post("/disputes", response_model=DisputeOut, status_code=201)
def create_dispute(body: DisputeIn, session: SessionDep):
    return open_dispute(session, body.transaction_id, body.reason)


@router.get("/accounts/{account_id}/disputes", response_model=List[DisputeOut])
def account_disputes(account_id: int, session: SessionDep):
    accounts_repo.get_account(session, account_id)
    return list_disputes(session, account_id)
