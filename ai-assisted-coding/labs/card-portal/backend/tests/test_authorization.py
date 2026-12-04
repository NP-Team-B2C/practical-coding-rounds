def auth(client, account, card, amount_cents, auth_id="a-1", category="dining", merchant="Corner Cafe"):
    return client.post("/authorizations", json={
        "account_id": account.id, "card_id": card.id, "merchant": merchant,
        "category": category, "amount_cents": amount_cents, "auth_id": auth_id,
    })


def test_approved_purchase_places_a_pending_hold(client, factory):
    account = factory.account()
    card = factory.card(account)
    body = auth(client, account, card, 4_250).json()
    assert body["approved"] is True
    assert body["transaction"]["status"] == "pending"
    assert body["transaction"]["amount_cents"] == 4_250


def test_declines_when_purchase_exceeds_available_credit(client, factory):
    account = factory.account(credit_limit_cents=10_000)
    card = factory.card(account)
    factory.purchase(account, card, 9_000)
    body = auth(client, account, card, 2_000).json()
    assert body["approved"] is False
    assert body["reason"] == "insufficient_credit"
    assert body["transaction"]["status"] == "declined"


def test_purchase_of_exactly_the_available_credit_is_approved(client, factory):
    account = factory.account(credit_limit_cents=10_000)
    card = factory.card(account)
    factory.purchase(account, card, 9_000)
    assert auth(client, account, card, 1_000).json()["approved"] is True


def test_closed_card_is_declined(client, factory):
    account = factory.account()
    card = factory.card(account, status="closed")
    body = auth(client, account, card, 500).json()
    assert (body["approved"], body["reason"]) == (False, "card_closed")


def test_closed_account_is_declined(client, factory):
    account = factory.account(status="closed")
    card = factory.card(account)
    assert auth(client, account, card, 500).json()["reason"] == "account_closed"


def test_network_retry_returns_the_same_transaction(client, factory):
    account = factory.account()
    card = factory.card(account)
    first = auth(client, account, card, 1_500, auth_id="net-77").json()
    retry = auth(client, account, card, 1_500, auth_id="net-77").json()
    assert retry["transaction"]["id"] == first["transaction"]["id"]
    summary = client.get(f"/accounts/{account.id}/summary").json()
    assert summary["pending_holds_cents"] == 1_500


def test_amount_must_be_positive(client, factory):
    account = factory.account()
    card = factory.card(account)
    resp = auth(client, account, card, 0)
    assert resp.status_code == 422
    assert resp.json()["error"] == "invalid_amount"


def test_card_must_belong_to_the_account(client, factory):
    account = factory.account()
    other = factory.account()
    card = factory.card(other)
    assert auth(client, account, card, 500).json()["error"] == "card_account_mismatch"


def test_category_is_normalized(client, factory):
    account = factory.account()
    card = factory.card(account)
    assert auth(client, account, card, 500, auth_id="x1", category=" Dining ").json()["transaction"]["category"] == "dining"
    assert auth(client, account, card, 500, auth_id="x2", category="pets").json()["transaction"]["category"] == "other"


def test_posting_settles_a_pending_transaction(client, factory):
    account = factory.account()
    card = factory.card(account)
    txn_id = auth(client, account, card, 2_000).json()["transaction"]["id"]
    posted = client.post(f"/transactions/{txn_id}/post").json()
    assert posted["status"] == "posted"
    summary = client.get(f"/accounts/{account.id}/summary").json()
    assert (summary["posted_balance_cents"], summary["pending_holds_cents"]) == (2_000, 0)
    assert client.post(f"/transactions/{txn_id}/post").status_code == 409
