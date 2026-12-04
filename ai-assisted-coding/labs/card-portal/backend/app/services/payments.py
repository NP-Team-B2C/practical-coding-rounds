"""Customer payments toward the card balance."""
from datetime import date
from typing import List, Optional

from sqlalchemy.orm import Session

from app import clock
from app.errors import ValidationFailed
from app.models import Payment
from app.repositories import accounts as accounts_repo
from app.repositories import payments as payments_repo


def schedule_payment(
    session: Session, account_id: int, amount_cents: int, scheduled_for: Optional[date] = None, source: str = "manual"
) -> Payment:
    accounts_repo.get_account(session, account_id)
    if amount_cents <= 0:
        raise ValidationFailed("amount_cents must be positive", code="invalid_amount")
    today = clock.today()
    day = scheduled_for or today
    if day < today:
        raise ValidationFailed("payments cannot be scheduled in the past", code="past_date")
    payment = Payment(
        account_id=account_id,
        amount_cents=amount_cents,
        status="scheduled",
        source=source,
        scheduled_for=day,
        created_at=clock.now(),
    )
    if day == today:  # same-day payments apply at once
        payment.status = "completed"
        payment.completed_at = clock.now()
    session.add(payment)
    session.commit()
    return payment


def run_due_payments(session: Session) -> List[Payment]:
    """Complete every scheduled payment whose date has arrived. Runs from a nightly job."""
    due = payments_repo.due_on_or_before(session, clock.today())
    for payment in due:
        payment.status = "completed"
        payment.completed_at = clock.now()
    session.commit()
    return due
