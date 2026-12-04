def refund(client, txn_id, amount_cents, key):
    headers = {"Idempotency-Key": key} if key else {}
    return client.post(f"/transactions/{txn_id}/refunds", json={"amount_cents": amount_cents}, headers=headers)


def test_full_refund_credits_the_account(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 8_000)
    resp = refund(client, purchase.id, 8_000, "r-1")
    assert resp.status_code == 201
    body = resp.json()
    assert (body["kind"], body["amount_cents"], body["original_txn_id"]) == ("refund", -8_000, purchase.id)
    assert client.get(f"/accounts/{account.id}/summary").json()["posted_balance_cents"] == 0


def test_partial_refunds_add_up_to_the_original(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 10_000)
    assert refund(client, purchase.id, 4_000, "r-1").status_code == 201
    assert refund(client, purchase.id, 6_000, "r-2").status_code == 201
    over = refund(client, purchase.id, 1, "r-3")
    assert over.status_code == 422
    assert over.json()["error"] == "refund_exceeds_original"


def test_pending_purchase_cannot_be_refunded(client, factory):
    account = factory.account()
    card = factory.card(account)
    pending = factory.purchase(account, card, 3_000, status="pending")
    resp = refund(client, pending.id, 3_000, "r-1")
    assert (resp.status_code, resp.json()["error"]) == (409, "not_refundable")


def test_idempotency_key_is_required(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 3_000)
    resp = refund(client, purchase.id, 1_000, None)
    assert (resp.status_code, resp.json()["error"]) == (422, "idempotency_key_required")
