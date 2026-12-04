from fastapi import APIRouter

from app.api.deps import SessionDep
from app.repositories import accounts as accounts_repo
from app.schemas import RewardsOut
from app.services.rewards import rewards_balance

router = APIRouter(tags=["rewards"])


@router.get("/accounts/{account_id}/rewards", response_model=RewardsOut)
def get_rewards(account_id: int, session: SessionDep):
    accounts_repo.get_account(session, account_id)
    return RewardsOut(account_id=account_id, points=rewards_balance(session, account_id))
