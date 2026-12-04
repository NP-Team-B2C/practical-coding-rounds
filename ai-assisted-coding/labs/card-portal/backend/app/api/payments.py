from typing import List

from fastapi import APIRouter

from app.api.deps import SessionDep
from app.repositories import accounts as accounts_repo
from app.repositories import payments as payments_repo
from app.schemas import PaymentIn, PaymentOut
from app.services.payments import run_due_payments, schedule_payment

router = APIRouter(tags=["payments"])


@router.get("/accounts/{account_id}/payments", response_model=List[PaymentOut])
def list_payments(account_id: int, session: SessionDep):
    accounts_repo.get_account(session, account_id)
    return payments_repo.list_for_account(session, account_id)


@router.post("/accounts/{account_id}/payments", response_model=PaymentOut, status_code=201)
def create_payment(account_id: int, body: PaymentIn, session: SessionDep):
    return schedule_payment(session, account_id, body.amount_cents, body.scheduled_for)


@router.post("/payments/run-due", response_model=List[PaymentOut])
def run_due(session: SessionDep):
    return run_due_payments(session)
