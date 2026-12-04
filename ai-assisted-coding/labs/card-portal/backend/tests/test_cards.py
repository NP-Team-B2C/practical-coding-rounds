def test_list_cards(client, factory):
    account = factory.account()
    factory.card(account, last4="1111")
    factory.card(account, last4="2222", kind="virtual")
    cards = client.get(f"/accounts/{account.id}/cards").json()
    assert [(c["last4"], c["kind"]) for c in cards] == [("1111", "physical"), ("2222", "virtual")]


def test_freeze_and_unfreeze(client, factory):
    account = factory.account()
    card = factory.card(account)
    assert client.post(f"/cards/{card.id}/freeze").json()["status"] == "frozen"
    assert client.post(f"/cards/{card.id}/unfreeze").json()["status"] == "active"


def test_closed_cards_cannot_change(client, factory):
    account = factory.account()
    card = factory.card(account, status="closed")
    resp = client.post(f"/cards/{card.id}/freeze")
    assert (resp.status_code, resp.json()["error"]) == (409, "card_closed")


def test_replace_closes_the_old_card(client, factory):
    account = factory.account()
    card = factory.card(account, last4="4821")
    new = client.post(f"/cards/{card.id}/replace").json()
    assert (new["last4"], new["status"]) == ("5932", "active")
    statuses = {c["id"]: c["status"] for c in client.get(f"/accounts/{account.id}/cards").json()}
    assert statuses[card.id] == "closed"
