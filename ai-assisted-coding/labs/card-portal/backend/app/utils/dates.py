"""Calendar helpers for statement periods.

A statement "closes" on the account's statement_day. The period for a statement that closes on
date E runs from the day after the previous closing date through E, both days included.
"""
from datetime import date, datetime, time, timedelta
from typing import Tuple


def add_months(d: date, months: int) -> date:
    """Same day-of-month `months` later. Only used with days 1-28, which exist in every month."""
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    return date(year, month, d.day)


def latest_closing_date(statement_day: int, on_or_before: date) -> date:
    """Most recent closing date that is on or before `on_or_before`."""
    candidate = date(on_or_before.year, on_or_before.month, statement_day)
    if candidate > on_or_before:
        candidate = add_months(candidate, -1)
    return candidate


def statement_period(statement_day: int, closing_date: date) -> Tuple[date, date]:
    """(period_start, period_end) for the statement closing on `closing_date`. Both inclusive."""
    if closing_date.day != statement_day:
        raise ValueError("closing_date must fall on the statement day")
    previous_close = add_months(closing_date, -1)
    return previous_close + timedelta(days=1), closing_date


def start_of_day(d: date) -> datetime:
    return datetime.combine(d, time.min)


def end_of_day_exclusive(d: date) -> datetime:
    """Midnight at the start of the next day: use with `<` to include the whole of day `d`."""
    return datetime.combine(d + timedelta(days=1), time.min)


def days_inclusive(start: date, end: date) -> int:
    return (end - start).days + 1
