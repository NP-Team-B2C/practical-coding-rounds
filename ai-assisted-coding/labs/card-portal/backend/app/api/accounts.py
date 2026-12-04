from typing import Optional

from fastapi import APIRouter, Query

from app import config
from app.api.deps import SessionDep
from app.api.pagination import offset_for, total_pages
from app.repositories import accounts as accounts_repo
from app.repositories import statements as statements_repo
from app.repositories import transactions as txn_repo
from app.schemas import AccountOut, CustomerOut, StatementOut, SummaryOut, TransactionOut, TransactionPage
from app.services.balances import account_balances
from app.services.rewards import rewards_balance

router = APIRouter(tags=["accounts"])


@router.get("/customers/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, session: SessionDep):
    customer = accounts_repo.get_customer(session, customer_id)
    return CustomerOut(id=customer.id, name=customer.name, email=customer.email,
                       account_ids=[a.id for a in customer.accounts])


@router.get("/accounts/{account_id}", response_model=AccountOut)
def get_account(account_id: int, session: SessionDep):
    return accounts_repo.get_account(session, account_id)


@router.get("/accounts/{account_id}/summary", response_model=SummaryOut)
def account_summary(account_id: int, session: SessionDep):
    account = accounts_repo.get_account(session, account_id)
    balances = account_balances(session, account)
    latest = statements_repo.latest_for_account(session, account.id)
    return SummaryOut(
        account_id=account.id,
        credit_limit_cents=balances.credit_limit_cents,
        posted_balance_cents=balances.posted_balance_cents,
        pending_holds_cents=balances.pending_holds_cents,
        available_credit_cents=balances.available_credit_cents,
        rewards_points=rewards_balance(session, account.id),
        last_statement=StatementOut.model_validate(latest) if latest else None,
    )


@router.get("/accounts/{account_id}/transactions", response_model=TransactionPage)
def list_transactions(
    account_id: int,
    session: SessionDep,
    status: Optional[str] = Query(None, pattern="^(pending|posted|declined|reversed)$"),
    q: Optional[str] = Query(None, max_length=60),
    page: int = Query(1, ge=1),
    page_size: int = Query(config.DEFAULT_PAGE_SIZE, ge=1, le=config.MAX_PAGE_SIZE),
):
    accounts_repo.get_account(session, account_id)
    rows, total = txn_repo.search(session, account_id, status, q, offset_for(page, page_size), page_size)
    return TransactionPage(
        items=[TransactionOut.model_validate(r) for r in rows],
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages(total, page_size),
    )
