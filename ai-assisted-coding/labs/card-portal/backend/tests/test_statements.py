from datetime import date

from app import clock
from conftest import at


def generate(client, account, closing_date=None):
    body = {"closing_date": closing_date.isoformat()} if closing_date else {}
    return client.post(f"/accounts/{account.id}/statements", json=body)


def test_statement_totals_for_the_period(client, factory):
    account = factory.account()
    card = factory.card(account)
    factory.purchase(account, card, 12_000, created_at=at(2026, 2, 20))
    factory.purchase(account, card, 3_000, created_at=at(2026, 3, 2))
    factory.purchase(account, card, 9_999, created_at=at(2026, 2, 10))   # previous period
    factory.payment(account, 5_000, completed_at=at(2026, 3, 1))
    resp = generate(client, account, date(2026, 3, 15))
    assert resp.status_code == 201
    s = resp.json()
    assert (s["period_start"], s["period_end"]) == ("2026-02-16", "2026-03-15")
    assert (s["purchases_cents"], s["payments_cents"], s["opening_balance_cents"]) == (15_000, 5_000, 0)
    assert s["closing_balance_cents"] == 10_000
    assert s["due_date"] == "2026-04-09"


def test_defaults_to_the_latest_closed_period(client, factory):
    account = factory.account()
    assert generate(client, account).json()["period_end"] == "2026-03-15"


def test_credits_reduce_the_closing_balance(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 10_000, created_at=at(2026, 3, 1))
    clock.freeze(at(2026, 3, 9))       # the merchant refunds on March 9
    client.post(f"/transactions/{purchase.id}/refunds", json={"amount_cents": 2_500}, headers={"Idempotency-Key": "k1"})
    clock.freeze(at(2026, 3, 20))
    s = generate(client, account, date(2026, 3, 15)).json()
    assert (s["purchases_cents"], s["credits_cents"], s["closing_balance_cents"]) == (10_000, 2_500, 7_500)


def test_opening_balance_carries_over_and_no_interest_when_paid_in_full(client, factory):
    account = factory.account()
    card = factory.card(account)
    factory.purchase(account, card, 20_000, created_at=at(2026, 1, 20))
    february = generate(client, account, date(2026, 2, 15)).json()
    factory.payment(account, 20_000, completed_at=at(2026, 3, 5))
    march = generate(client, account, date(2026, 3, 15)).json()
    assert february["closing_balance_cents"] == 20_000
    assert march["opening_balance_cents"] == 20_000
    assert march["interest_cents"] == 0
    assert march["closing_balance_cents"] == 0
    assert march["minimum_due_cents"] == 0


def test_interest_is_charged_on_an_unpaid_balance(client, factory):
    account = factory.account(apr_bps=2400)
    card = factory.card(account)
    factory.purchase(account, card, 100_000, created_at=at(2026, 1, 20))
    generate(client, account, date(2026, 2, 15))
    march = generate(client, account, date(2026, 3, 15)).json()
    assert march["interest_cents"] > 0
    assert march["closing_balance_cents"] == 100_000 + march["interest_cents"]


def test_minimum_due_has_a_floor_and_never_exceeds_the_balance(client, factory):
    account = factory.account()
    card = factory.card(account)
    factory.purchase(account, card, 1_800, created_at=at(2026, 3, 3))
    small = generate(client, account, date(2026, 3, 15)).json()
    assert small["minimum_due_cents"] == 1_800                     # $18 balance: pay it all

    other = factory.account()
    other_card = factory.card(other)
    factory.purchase(other, other_card, 400_000, created_at=at(2026, 3, 3))
    big = generate(client, other, date(2026, 3, 15)).json()
    assert big["minimum_due_cents"] == 4_000                       # 1% of $4,000


def test_cannot_generate_the_same_period_twice_or_a_future_one(client, factory):
    account = factory.account()
    assert generate(client, account, date(2026, 3, 15)).status_code == 201
    assert generate(client, account, date(2026, 3, 15)).status_code == 409
    assert generate(client, account, date(2026, 4, 15)).json()["error"] == "future_period"


def test_list_statements_newest_first(client, factory):
    account = factory.account()
    generate(client, account, date(2026, 2, 15))
    generate(client, account, date(2026, 3, 15))
    ends = [s["period_end"] for s in client.get(f"/accounts/{account.id}/statements").json()]
    assert ends == ["2026-03-15", "2026-02-15"]
