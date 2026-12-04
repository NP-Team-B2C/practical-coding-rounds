from datetime import date

import pytest

from app.utils.dates import add_months, days_inclusive, latest_closing_date, statement_period
from app.utils.money import format_usd, percent_of, round_half_up, to_dollars


@pytest.mark.parametrize("num,den,expected", [(5, 2, 3), (4, 2, 2), (7, 3, 2), (-5, 2, -3), (1, 3, 0), (2, 3, 1)])
def test_round_half_up(num, den, expected):
    assert round_half_up(num, den) == expected


def test_percent_of_rounds_half_up():
    assert percent_of(12_350, 1) == 124   # 123.5 -> 124
    assert percent_of(10_000, 1) == 100


def test_to_dollars_and_format_usd():
    assert to_dollars(1234) == "12.34"
    assert to_dollars(-50) == "-0.50"
    assert format_usd(1_234_567) == "$12,345.67"
    assert format_usd(-50) == "-$0.50"


def test_add_months_crosses_year():
    assert add_months(date(2026, 11, 15), 3) == date(2027, 2, 15)
    assert add_months(date(2026, 1, 15), -1) == date(2025, 12, 15)


def test_latest_closing_date():
    assert latest_closing_date(15, date(2026, 3, 20)) == date(2026, 3, 15)
    assert latest_closing_date(15, date(2026, 3, 15)) == date(2026, 3, 15)
    assert latest_closing_date(15, date(2026, 3, 14)) == date(2026, 2, 15)


def test_statement_period_is_inclusive():
    start, end = statement_period(15, date(2026, 3, 15))
    assert (start, end) == (date(2026, 2, 16), date(2026, 3, 15))
    assert days_inclusive(start, end) == 28
