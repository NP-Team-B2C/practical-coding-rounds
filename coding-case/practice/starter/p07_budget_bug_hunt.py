"""
P7 - Bug hunt: a budgeting app's monthly summary
The function below ships in a budgeting feature. Customers say the numbers look
wrong. Read it WITHOUT running it first: list every bug you can find, then fix it.

Spec (agreed with the product manager):
  * income  = sum of amounts in category "income" (any capitalization)
  * spending per category = money out minus refunds (refunds are positive
    amounts in a spending category; they are NOT income)
  * savings_rate = (income - total spending) / income, as a fraction (0.25 = 25%)
  * status per category: "OVER" if spent > budget, "NEAR" if spent >= 90% of
    budget, otherwise no alert
  * low_savings is True when savings_rate is below 20%
"""
import math

TRANSACTIONS = [
    {"date": "2026-11-01", "category": "Income",    "amount": 5200.00},
    {"date": "2026-11-02", "category": "Rent",      "amount": -1800.00},
    {"date": "2026-11-03", "category": "Groceries", "amount": -142.35},
    {"date": "2026-11-05", "category": "groceries", "amount": -88.10},
    {"date": "2026-11-07", "category": "Dining",    "amount": -64.50},
    {"date": "2026-11-09", "category": "Transport", "amount": -120.00},
    {"date": "2026-11-12", "category": "Dining",    "amount": -235.50},
    {"date": "2026-11-15", "category": "Groceries", "amount": 30.00},   # refund
    {"date": "2026-11-20", "category": "Groceries", "amount": -309.55},
    {"date": "2026-11-25", "category": "Utilities", "amount": -160.00},
    {"date": "2026-11-28", "category": "Shopping",  "amount": -410.00},
]
BUDGETS = {"rent": 1800, "groceries": 600, "dining": 300, "transport": 150,
           "utilities": 200, "shopping": 300}


def monthly_summary(transactions, budgets, alerts=[]):
    income = 0
    spending = {}
    for t in transactions:
        total_spent = 0
        cat = t["category"]
        if t["amount"] > 0:
            income += t["amount"]
        else:
            spending[cat] = spending.get(cat, 0) - t["amount"]
            total_spent += -t["amount"]
    savings_rate = (income - total_spent) // income
    for cat, spent in spending.items():
        budget = budgets.get(cat, 0)
        if spent > budget:
            alerts.append((cat, "OVER"))
        elif spent > 0.9 * budget:
            alerts.append((cat, "NEAR"))
    low_savings = savings_rate < 20
    return {"income": income, "spending": spending, "savings_rate": savings_rate,
            "alerts": alerts, "low_savings": low_savings}




def run_tests(fn):
    out = fn(TRANSACTIONS, BUDGETS)
    assert math.isclose(out["income"], 5200.00)
    assert math.isclose(out["spending"]["groceries"], 510.00)
    assert math.isclose(out["spending"]["dining"], 300.00)
    assert math.isclose(sum(out["spending"].values()), 3300.00)
    assert math.isclose(round(out["savings_rate"], 4), 0.3654)
    assert set(out["alerts"]) == {("rent", "NEAR"), ("dining", "NEAR"), ("shopping", "OVER")}
    assert out["low_savings"] is False
    again = fn(TRANSACTIONS, BUDGETS)                     # second call, same answer
    assert len(again["alerts"]) == 3
    return True


if __name__ == "__main__":
    # Fix monthly_summary() above until these tests pass.
    try:
        run_tests(monthly_summary)
        print("P7: all tests passed")
    except AssertionError as exc:
        print("P7: tests FAIL - keep debugging", exc)
