def pay(client, account, amount_cents, scheduled_for=None):
    body = {"amount_cents": amount_cents}
    if scheduled_for:
        body["scheduled_for"] = scheduled_for
    return client.post(f"/accounts/{account.id}/payments", json=body)


def test_same_day_payment_completes_immediately(client, factory):
    account = factory.account()
    body = pay(client, account, 5_000).json()
    assert (body["status"], body["scheduled_for"], body["source"]) == ("completed", "2026-03-20", "manual")


def test_future_payment_is_scheduled_then_run_when_due(client, factory):
    from app import clock
    from conftest import at

    account = factory.account()
    body = pay(client, account, 7_500, "2026-03-25").json()
    assert body["status"] == "scheduled"
    assert client.post("/payments/run-due").json() == []
    clock.freeze(at(2026, 3, 25, 6))
    ran = client.post("/payments/run-due").json()
    assert [p["id"] for p in ran] == [body["id"]]
    assert client.get(f"/accounts/{account.id}/payments").json()[0]["status"] == "completed"


def test_past_dates_and_bad_amounts_are_rejected(client, factory):
    account = factory.account()
    assert pay(client, account, 1_000, "2026-03-19").json()["error"] == "past_date"
    assert pay(client, account, -5).json()["error"] == "invalid_amount"
