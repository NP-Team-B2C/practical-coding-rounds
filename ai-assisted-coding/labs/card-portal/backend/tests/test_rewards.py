def test_points_by_category_on_posted_purchases_only(client, factory):
    account = factory.account()
    card = factory.card(account)
    factory.purchase(account, card, 2_599, category="dining")      # 25 dollars x3
    factory.purchase(account, card, 10_000, category="groceries")  # 100 x2
    factory.purchase(account, card, 5_000, category="fuel")        # 50 x1
    factory.purchase(account, card, 9_900, category="dining", status="pending")
    assert client.get(f"/accounts/{account.id}/rewards").json()["points"] == 75 + 200 + 50
