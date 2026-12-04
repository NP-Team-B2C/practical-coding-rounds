# BUG-03: Purchases on the closing date land on the next statement: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`generate_statement` in `backend/app/services/statements.py` builds the period window as
`[start_of_day(period_start), start_of_day(period_end))`. The end is midnight at the *start* of the
closing date, so anything posted on the closing date is excluded (and lands in the next period).
Payments use the same window, so they shift too.

## How to find it quickly

1. Restate: both ends of the period are included as whole UTC days (BUSINESS_RULES.md, "Statements").
2. Path: `api/statements.py` -> `services/statements.py::generate_statement` ->
   `repositories/transactions.py::posted_between` (`posted_at >= start AND posted_at < end_exclusive`).
3. `utils/dates.py` already has `end_of_day_exclusive(d)` for exactly this; the statement code
   does not use it.
4. Reproduce with a purchase posted at 18:30 on the closing date.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "In backend/app/services/statements.py, explain exactly which datetimes the statement window covers for a statement closing on 2026-03-15. Use the helpers in app/utils/dates.py. Don't edit anything."
2. "Add a failing test: a purchase posted 2026-03-15 18:30 must be on the statement closing 2026-03-15, and one posted 2026-03-16 00:00 must not. Run it."
3. "Fix the window end so the closing date is included, using the existing helper, then run the whole backend suite."

## The change

```diff
--- a/backend/app/services/statements.py
+++ b/backend/app/services/statements.py
@@ -14,4 +14,5 @@
 from app.utils.dates import (
     days_inclusive,
+    end_of_day_exclusive,
     latest_closing_date,
     start_of_day,
@@ -36,5 +37,5 @@
 
     period_start, period_end = statement_period(account.statement_day, closing)
-    window_start, window_end = start_of_day(period_start), start_of_day(period_end)
+    window_start, window_end = start_of_day(period_start), end_of_day_exclusive(period_end)
 
     txns = txn_repo.posted_between(session, account.id, window_start, window_end)
```

## A regression test

```python
def test_closing_date_is_part_of_the_statement(client, factory):
    account = factory.account(statement_day=15)
    card = factory.card(account)
    factory.purchase(account, card, 4_000, created_at=at(2026, 3, 15, 9), posted_at=at(2026, 3, 15, 18, 30))
    factory.purchase(account, card, 1_000, created_at=at(2026, 3, 15, 23), posted_at=at(2026, 3, 16, 0, 0))
    s = client.post(f"/accounts/{account.id}/statements", json={"closing_date": "2026-03-15"}).json()
    assert s["purchases_cents"] == 4_000
```

## Explaining it in five minutes

- Symptom: activity on the closing date appeared on the next statement (and could trigger interest).
- Root cause: an off-by-one at the end of a half-open datetime range: the window stopped at
  00:00 on the closing date instead of 00:00 the day after.
- Fix: use `end_of_day_exclusive(period_end)`, the helper written for this. Purchases and payments
  share the window, so both are fixed.
- Evidence: boundary tests on both sides (18:30 on the 15th in, 00:00 on the 16th out); suite green.

## Follow-up questions

- **Why not `posted_at <= period_end`?** posted_at is a datetime: comparing with a date at midnight would still drop most of the last day. A half-open range [start, next midnight) is exact.
- **What about time zones?** The rule says whole UTC days. If the business wanted the customer's local day, the window must be built in that zone and converted to UTC; that is a product decision.
- **Do already generated statements need fixing?** Yes, potentially: identify statements with activity on their closing date and reissue or adjust them, with finance.

## Traps

- Adding `timedelta(days=1)` to the end *and* switching the repository to `<=`: that pulls in midnight of the next day.
- Fixing only purchases and leaving payments on a different window.

## Check your work

```bash
python drill.py check
```
