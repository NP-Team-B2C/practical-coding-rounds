# FEAT-04: Export transactions as CSV: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: which date decides inclusion, created or posted? (Created, UTC.) Include pending? (Yes,
   not declined.) Maximum range? (366 days.)
2. Patterns: list endpoint in `api/accounts.py`, money helper `utils/money.py::to_dollars`, date
   helpers `start_of_day` / `end_of_day_exclusive`.
3. Use the `csv` module (quoting) instead of joining strings with commas.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan the CSV export from TASK.md: endpoint, query, formatting helpers that already exist in the codebase. Plan only."
2. "Implement it in a small services/exports.py using the csv module, plus the route with the Content-Disposition header. Tests: header and rows, refunds negative, declines excluded, quoting, both range errors, unknown account."

## The change

```diff
--- a/backend/app/api/accounts.py
+++ b/backend/app/api/accounts.py
@@ -1,5 +1,6 @@
+from datetime import date
 from typing import Optional
 
-from fastapi import APIRouter, Query
+from fastapi import APIRouter, Query, Response
 
 from app import config
@@ -11,4 +12,5 @@
 from app.schemas import AccountOut, CustomerOut, StatementOut, SummaryOut, TransactionOut, TransactionPage
 from app.services.balances import account_balances
+from app.services.exports import transactions_csv
 from app.services.rewards import rewards_balance
 
@@ -44,4 +46,13 @@
 
 
+@router.get("/accounts/{account_id}/transactions/export")
+def export_transactions(account_id: int, start: date, end: date, session: SessionDep):
+    accounts_repo.get_account(session, account_id)
+    body = transactions_csv(session, account_id, start, end)
+    filename = f"transactions-{account_id}-{start.isoformat()}-{end.isoformat()}.csv"
+    return Response(content=body, media_type="text/csv",
+                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})
+
+
 @router.get("/accounts/{account_id}/transactions", response_model=TransactionPage)
 def list_transactions(

--- a/backend/app/repositories/transactions.py
+++ b/backend/app/repositories/transactions.py
@@ -69,4 +69,19 @@
 
 
+def created_between(session: Session, account_id: int, start: datetime, end_exclusive: datetime) -> List[Transaction]:
+    """Everything except declines, created in [start, end_exclusive), oldest first."""
+    stmt = (
+        select(Transaction)
+        .where(
+            Transaction.account_id == account_id,
+            Transaction.status != "declined",
+            Transaction.created_at >= start,
+            Transaction.created_at < end_exclusive,
+        )
+        .order_by(Transaction.created_at, Transaction.id)
+    )
+    return list(session.scalars(stmt))
+
+
 def search(
     session: Session,

--- a/backend/app/services/exports.py
+++ b/backend/app/services/exports.py
@@ -0,0 +1,29 @@
+"""CSV export of an account's transactions."""
+import csv
+import io
+from datetime import date
+
+from sqlalchemy.orm import Session
+
+from app.errors import ValidationFailed
+from app.repositories import transactions as txn_repo
+from app.utils.dates import days_inclusive, end_of_day_exclusive, start_of_day
+from app.utils.money import to_dollars
+
+MAX_EXPORT_DAYS = 366
+COLUMNS = ["date", "merchant", "category", "amount", "status", "kind"]
+
+
+def transactions_csv(session: Session, account_id: int, start: date, end: date) -> str:
+    if start > end:
+        raise ValidationFailed("start must be on or before end", code="invalid_range")
+    if days_inclusive(start, end) > MAX_EXPORT_DAYS:
+        raise ValidationFailed(f"export at most {MAX_EXPORT_DAYS} days at a time", code="range_too_long")
+    rows = txn_repo.created_between(session, account_id, start_of_day(start), end_of_day_exclusive(end))
+    out = io.StringIO()
+    writer = csv.writer(out)            # quotes fields that contain commas, quotes or newlines
+    writer.writerow(COLUMNS)
+    for t in rows:
+        writer.writerow([t.created_at.date().isoformat(), t.merchant, t.category,
+                         to_dollars(t.amount_cents), t.status, t.kind])
+    return out.getvalue()

--- a/backend/tests/test_export.py
+++ b/backend/tests/test_export.py
@@ -0,0 +1,19 @@
+import csv
+import io
+
+from conftest import at
+
+
+def test_export_rows_and_amounts(client, factory):
+    account = factory.account()
+    card = factory.card(account)
+    factory.purchase(account, card, 1_050, merchant="A, B & Co", created_at=at(2026, 3, 2))
+    resp = client.get(f"/accounts/{account.id}/transactions/export", params={"start": "2026-03-01", "end": "2026-03-31"})
+    rows = list(csv.reader(io.StringIO(resp.text)))
+    assert rows[1] == ["2026-03-02", "A, B & Co", "dining", "10.50", "posted", "purchase"]
+
+
+def test_reversed_range_is_rejected(client, factory):
+    account = factory.account()
+    resp = client.get(f"/accounts/{account.id}/transactions/export", params={"start": "2026-03-02", "end": "2026-03-01"})
+    assert resp.json()["error"] == "invalid_range"
```

## Explaining it in five minutes

- What: a CSV download for a date range.
- Design: validation and formatting in a service; one query for the inclusive UTC range ordered by
  time then id; the csv module handles commas and quotes; existing helpers for dollars and day edges.
- Tests parse the CSV back rather than comparing raw strings, so quoting is checked properly.
- Limits: 366 days keeps the response small; very large exports would stream or run as a job.

## Follow-up questions

- **How would you stop CSV injection in Excel?** Prefix cells that start with =, +, - or @ with a quote; merchant names come from outside, so it is worth doing.

## Check your work

```bash
python drill.py check
```
