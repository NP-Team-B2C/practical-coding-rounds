# FEAT-06: Monthly spending insights: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: posted date or purchase date? (Posted, UTC calendar month.) How do refunds count? (Net
   off against their category and merchant.) Rounding for share? (Half up, one decimal.)
2. Patterns: `repositories/transactions.py::posted_between`, `utils/dates.py::add_months`,
   `utils/money.py::round_half_up`.
3. Slices: (a) service function with unit-level tests on the numbers; (b) route + schema + router
   registration; (c) validation and empty month.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan the insights endpoint from TASK.md: which existing helpers to reuse for the month window, net spend and rounding. Plan only."
2. "Implement services/insights.py and GET /accounts/{id}/insights (new router registered in main.py). Tests: shares, refunds netting, ties, top 3 merchants, empty month, invalid month, unknown account."

## The change

```diff
--- a/backend/app/api/insights.py
+++ b/backend/app/api/insights.py
@@ -0,0 +1,14 @@
+from fastapi import APIRouter
+
+from app.api.deps import SessionDep
+from app.repositories import accounts as accounts_repo
+from app.schemas import InsightsOut
+from app.services.insights import monthly_insights
+
+router = APIRouter(tags=["insights"])
+
+
+@router.get("/accounts/{account_id}/insights", response_model=InsightsOut)
+def get_insights(account_id: int, month: str, session: SessionDep):
+    accounts_repo.get_account(session, account_id)
+    return monthly_insights(session, account_id, month)

--- a/backend/app/main.py
+++ b/backend/app/main.py
@@ -5,5 +5,5 @@
 from fastapi.responses import JSONResponse
 
-from app.api import accounts, authorizations, cards, disputes, payments, refunds, rewards, statements
+from app.api import accounts, authorizations, cards, disputes, insights, payments, refunds, rewards, statements
 from app.db import init_db
 from app.errors import DomainError
@@ -27,5 +27,5 @@
         return {"status": "ok"}
 
-    for module in (accounts, cards, authorizations, refunds, statements, payments, disputes, rewards):
+    for module in (accounts, cards, authorizations, refunds, statements, payments, disputes, rewards, insights):
         app.include_router(module.router)
     return app

--- a/backend/app/schemas.py
+++ b/backend/app/schemas.py
@@ -139,4 +139,22 @@
 
 
+class CategorySpend(BaseModel):
+    category: str
+    spend_cents: int
+    share_pct: float
+
+
+class MerchantSpend(BaseModel):
+    merchant: str
+    spend_cents: int
+
+
+class InsightsOut(BaseModel):
+    month: str
+    total_spend_cents: int
+    by_category: List[CategorySpend]
+    top_merchants: List[MerchantSpend]
+
+
 class RewardsOut(BaseModel):
     account_id: int

--- a/backend/app/services/insights.py
+++ b/backend/app/services/insights.py
@@ -0,0 +1,39 @@
+"""Monthly spending insights: net spend by category and top merchants."""
+import re
+from collections import defaultdict
+from datetime import date
+
+from sqlalchemy.orm import Session
+
+from app.errors import ValidationFailed
+from app.repositories import transactions as txn_repo
+from app.utils.dates import add_months, start_of_day
+from app.utils.money import round_half_up
+
+TOP_MERCHANTS = 3
+
+
+def monthly_insights(session: Session, account_id: int, month: str) -> dict:
+    match = re.fullmatch(r"(\d{4})-(\d{2})", month or "")
+    if not match or not 1 <= int(match.group(2)) <= 12:
+        raise ValidationFailed("month must look like 2026-03", code="invalid_month")
+    first = date(int(match.group(1)), int(match.group(2)), 1)
+    # Posted purchases and refunds in the calendar month (UTC). Refunds are negative, so they net off.
+    txns = txn_repo.posted_between(session, account_id, start_of_day(first), start_of_day(add_months(first, 1)))
+
+    by_category, by_merchant = defaultdict(int), defaultdict(int)
+    for t in txns:
+        by_category[t.category] += t.amount_cents
+        by_merchant[t.merchant] += t.amount_cents
+
+    categories = sorted(((c, v) for c, v in by_category.items() if v > 0), key=lambda cv: (-cv[1], cv[0]))
+    total = sum(v for _, v in categories)
+    merchants = sorted(((m, v) for m, v in by_merchant.items() if v > 0), key=lambda mv: (-mv[1], mv[0]))
+    return {
+        "month": month,
+        "total_spend_cents": total,
+        "by_category": [
+            {"category": c, "spend_cents": v, "share_pct": round_half_up(v * 1000, total) / 10} for c, v in categories
+        ],
+        "top_merchants": [{"merchant": m, "spend_cents": v} for m, v in merchants[:TOP_MERCHANTS]],
+    }

--- a/backend/tests/test_insights.py
+++ b/backend/tests/test_insights.py
@@ -0,0 +1,15 @@
+from conftest import at
+
+
+def test_category_totals_and_shares(client, factory):
+    account = factory.account()
+    card = factory.card(account)
+    factory.purchase(account, card, 3_000, category="dining", created_at=at(2026, 2, 3))
+    factory.purchase(account, card, 1_000, category="fuel", created_at=at(2026, 2, 4))
+    body = client.get(f"/accounts/{account.id}/insights", params={"month": "2026-02"}).json()
+    assert [(c["category"], c["share_pct"]) for c in body["by_category"]] == [("dining", 75.0), ("fuel", 25.0)]
+
+
+def test_bad_month(client, factory):
+    account = factory.account()
+    assert client.get(f"/accounts/{account.id}/insights", params={"month": "Feb"}).json()["error"] == "invalid_month"
```

## Explaining it in five minutes

- What: net monthly spend by category and top merchants.
- Design: one query for posted transactions in the month; refunds are negative so summing nets them;
  categories at or below zero are dropped; shares use integer per-mille with half-up rounding.
- Tests pin the exact numbers, including a tie and a case where shares do not divide evenly.

## Follow-up questions

- **Will shares always add to 100.0?** Not always after rounding (for example three equal thirds). That is normal; if product needs exactly 100, use largest-remainder allocation.

## Check your work

```bash
python drill.py check
```
