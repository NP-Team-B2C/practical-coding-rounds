from conftest import at


def dispute(client, txn_id, reason="Item never arrived"):
    return client.post("/disputes", json={"transaction_id": txn_id, "reason": reason})


def test_open_a_dispute(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 4_000, created_at=at(2026, 3, 1))
    resp = dispute(client, purchase.id)
    assert resp.status_code == 201
    assert resp.json()["status"] == "open"
    assert len(client.get(f"/accounts/{account.id}/disputes").json()) == 1


def test_cannot_dispute_pending_old_or_already_disputed(client, factory):
    account = factory.account()
    card = factory.card(account)
    pending = factory.purchase(account, card, 4_000, status="pending")
    old = factory.purchase(account, card, 4_000, created_at=at(2025, 12, 1))
    recent = factory.purchase(account, card, 4_000, created_at=at(2026, 3, 10))
    assert dispute(client, pending.id).json()["error"] == "not_disputable"
    assert dispute(client, old.id).json()["error"] == "dispute_window_closed"
    assert dispute(client, recent.id).status_code == 201
    assert dispute(client, recent.id).json()["error"] == "dispute_exists"


def test_reason_is_required(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 4_000)
    assert dispute(client, purchase.id, reason="  ").json()["error"] == "reason_required"
