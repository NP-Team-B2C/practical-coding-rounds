from datetime import timedelta

from conftest import FROZEN_NOW, at


def test_get_customer_lists_accounts(client, factory):
    account = factory.account()
    body = client.get(f"/customers/{account.customer_id}").json()
    assert body["account_ids"] == [account.id]


def test_unknown_account_is_404_with_error_code(client):
    resp = client.get("/accounts/999")
    assert resp.status_code == 404
    assert resp.json()["error"] == "not_found"


def test_summary_uses_posted_transactions_and_payments(client, factory):
    account = factory.account(credit_limit_cents=100_000)
    card = factory.card(account)
    factory.purchase(account, card, 30_000)
    factory.purchase(account, card, 5_000, category="groceries")
    factory.payment(account, 10_000, completed_at=at(2026, 3, 18))
    body = client.get(f"/accounts/{account.id}/summary").json()
    assert body["posted_balance_cents"] == 25_000
    assert body["available_credit_cents"] == 75_000
    assert body["rewards_points"] == 300 * 3 + 50 * 2
    assert body["last_statement"] is None


def test_transactions_newest_first(client, factory):
    account = factory.account()
    card = factory.card(account)
    old = factory.purchase(account, card, 1_000, merchant="Old", created_at=at(2026, 3, 1))
    new = factory.purchase(account, card, 2_000, merchant="New", created_at=at(2026, 3, 10))
    items = client.get(f"/accounts/{account.id}/transactions").json()["items"]
    assert [t["id"] for t in items] == [new.id, old.id]


def test_filter_by_status(client, factory):
    account = factory.account()
    card = factory.card(account)
    factory.purchase(account, card, 1_000)
    pending = factory.purchase(account, card, 2_000, status="pending")
    body = client.get(f"/accounts/{account.id}/transactions", params={"status": "pending"}).json()
    assert [t["id"] for t in body["items"]] == [pending.id]
    assert body["total"] == 1


def test_search_by_merchant_or_category(client, factory):
    account = factory.account()
    card = factory.card(account)
    factory.purchase(account, card, 1_000, merchant="Blue Bottle Coffee", category="dining")
    factory.purchase(account, card, 2_000, merchant="Shell", category="fuel")
    by_name = client.get(f"/accounts/{account.id}/transactions", params={"q": "bottle"}).json()
    by_category = client.get(f"/accounts/{account.id}/transactions", params={"q": "fuel"}).json()
    assert [t["merchant"] for t in by_name["items"]] == ["Blue Bottle Coffee"]
    assert [t["merchant"] for t in by_category["items"]] == ["Shell"]


def test_second_page_continues_where_the_first_stopped(client, factory):
    account = factory.account()
    card = factory.card(account)
    for i in range(5):
        factory.purchase(account, card, 100 + i, created_at=FROZEN_NOW - timedelta(days=10 - i))
    url = f"/accounts/{account.id}/transactions"
    first = client.get(url, params={"page": 1, "page_size": 2}).json()
    second = client.get(url, params={"page": 2, "page_size": 2}).json()
    assert [t["amount_cents"] for t in first["items"]] == [104, 103]
    assert [t["amount_cents"] for t in second["items"]] == [102, 101]
    assert first["total"] == 5


def test_page_counts_for_small_and_exact_lists(client, factory):
    account = factory.account()
    card = factory.card(account)
    url = f"/accounts/{account.id}/transactions"
    assert client.get(url).json()["total_pages"] == 1          # empty list: one empty page
    for i in range(4):
        factory.purchase(account, card, 100 + i)
    assert client.get(url, params={"page_size": 2}).json()["total_pages"] == 2


def test_page_size_is_capped(client, factory):
    account = factory.account()
    resp = client.get(f"/accounts/{account.id}/transactions", params={"page_size": 500})
    assert resp.status_code == 422
