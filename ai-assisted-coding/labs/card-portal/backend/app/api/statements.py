from typing import List

from fastapi import APIRouter

from app.api.deps import SessionDep
from app.repositories import accounts as accounts_repo
from app.repositories import statements as statements_repo
from app.schemas import StatementIn, StatementOut
from app.services.statements import generate_statement

router = APIRouter(tags=["statements"])


@router.get("/accounts/{account_id}/statements", response_model=List[StatementOut])
def list_statements(account_id: int, session: SessionDep):
    accounts_repo.get_account(session, account_id)
    return statements_repo.list_for_account(session, account_id)


@router.post("/accounts/{account_id}/statements", response_model=StatementOut, status_code=201)
def create_statement(account_id: int, body: StatementIn, session: SessionDep):
    return generate_statement(session, account_id, body.closing_date)
