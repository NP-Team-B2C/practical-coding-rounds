"""Monthly statements. See docs/BUSINESS_RULES.md, "Statements" and "Interest"."""
from datetime import date, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app import clock, config
from app.errors import Conflict, ValidationFailed
from app.models import Statement
from app.repositories import accounts as accounts_repo
from app.repositories import payments as payments_repo
from app.repositories import statements as statements_repo
from app.repositories import transactions as txn_repo
from app.utils.dates import (
    days_inclusive,
    end_of_day_exclusive,
    latest_closing_date,
    start_of_day,
    statement_period,
)
from app.utils.money import percent_of, round_half_up


def generate_statement(session: Session, account_id: int, closing_date: Optional[date] = None) -> Statement:
    account = accounts_repo.get_account(session, account_id)
    today = clock.today()
    closing = closing_date or latest_closing_date(account.statement_day, today)
    if closing > today:
        raise ValidationFailed("a statement cannot close in the future", code="future_period")
    if closing.day != account.statement_day:
        raise ValidationFailed(f"statements for this account close on day {account.statement_day}", code="wrong_closing_day")
    if statements_repo.find_by_period_end(session, account.id, closing) is not None:
        raise Conflict("a statement already exists for this period", code="statement_exists")
    previous = statements_repo.latest_for_account(session, account.id)
    if previous is not None and previous.period_end > closing:
        raise Conflict("statements must be generated in date order", code="out_of_order")

    period_start, period_end = statement_period(account.statement_day, closing)
    window_start, window_end = start_of_day(period_start), end_of_day_exclusive(period_end)

    txns = txn_repo.posted_between(session, account.id, window_start, window_end)
    purchases = sum(t.amount_cents for t in txns if t.amount_cents > 0)
    credits = -sum(t.amount_cents for t in txns if t.amount_cents < 0)
    payments = payments_repo.completed_between(session, account.id, window_start, window_end)
    opening = previous.closing_balance_cents if previous is not None else 0

    interest = interest_for_period(opening, payments, account.apr_bps, period_start, period_end)
    fees = 0
    closing_balance = opening + purchases - credits - payments + interest + fees

    statement = Statement(
        account_id=account.id,
        period_start=period_start,
        period_end=period_end,
        opening_balance_cents=opening,
        purchases_cents=purchases,
        credits_cents=credits,
        payments_cents=payments,
        interest_cents=interest,
        fees_cents=fees,
        closing_balance_cents=closing_balance,
        minimum_due_cents=minimum_due(closing_balance, interest, fees),
        due_date=period_end + timedelta(days=config.PAYMENT_DUE_DAYS),
        created_at=clock.now(),
    )
    session.add(statement)
    session.commit()
    return statement


def interest_for_period(opening_cents: int, payments_cents: int, apr_bps: int, start: date, end: date) -> int:
    """Simplified method: interest on the part of the opening balance left unpaid this period."""
    unpaid = max(opening_cents - payments_cents, 0)
    if unpaid == 0:
        return 0
    days = days_inclusive(start, end)
    return round_half_up(unpaid * apr_bps * days, 10_000 * config.DAYS_IN_YEAR)


def minimum_due(closing_cents: int, interest_cents: int, fees_cents: int) -> int:
    if closing_cents <= 0:
        return 0
    amount = max(config.MIN_PAYMENT_FLOOR_CENTS, percent_of(closing_cents, config.MIN_PAYMENT_PERCENT) + interest_cents + fees_cents)
    return min(amount, closing_cents)
