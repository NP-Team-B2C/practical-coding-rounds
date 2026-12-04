"""Balance math for an account. See docs/BUSINESS_RULES.md, "Balances and available credit"."""
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models import Account
from app.repositories import payments as payments_repo
from app.repositories import transactions as txn_repo


@dataclass(frozen=True)
class Balances:
    credit_limit_cents: int
    posted_balance_cents: int   # posted purchases - posted credits - completed payments
    pending_holds_cents: int    # authorized purchases that have not posted yet
    available_credit_cents: int


def account_balances(session: Session, account: Account) -> Balances:
    posted = txn_repo.sum_posted(session, account.id) - payments_repo.completed_total(session, account.id)
    pending = txn_repo.sum_pending_purchases(session, account.id)
    available = max(account.credit_limit_cents - posted - pending, 0)
    return Balances(
        credit_limit_cents=account.credit_limit_cents,
        posted_balance_cents=posted,
        pending_holds_cents=pending,
        available_credit_cents=available,
    )
