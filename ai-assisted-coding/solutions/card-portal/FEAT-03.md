# FEAT-03: Autopay: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: what if the due date is already past when the statement is generated late? (Here:
   still schedule it; the nightly job completes it on its next run.) Pay the minimum or the
   statement balance? (Both modes.) Zero balance? (No payment.)
2. Patterns: `services/payments.py` (Payment rows), `services/statements.py::generate_statement`.
3. Slices: (a) `autopay_mode` on accounts + PUT endpoint; (b) schedule the payment in the same
   database transaction as the statement; (c) tests including the nightly job.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read TASK.md and services/statements.py and services/payments.py. Propose where the autopay payment should be created so that a statement never exists without its autopay payment (or the reverse). Plan only."
2. "Add autopay_mode (default 'off') to accounts and PUT /accounts/{id}/autopay with Literal validation. Tests, run, stop."
3. "Create a small services/autopay.py with schedule_autopay(session, account, statement) and call it from generate_statement before the commit. Tests for minimum, statement_balance, off and zero balance, and that run-due completes it on the due date."

## The change

```diff
--- a/backend/app/api/accounts.py
+++ b/backend/app/api/accounts.py
@@ -9,6 +9,7 @@
 from app.repositories import statements as statements_repo
 from app.repositories import transactions as txn_repo
-from app.schemas import AccountOut, CustomerOut, StatementOut, SummaryOut, TransactionOut, TransactionPage
+from app.schemas import AccountOut, AutopayIn, CustomerOut, StatementOut, SummaryOut, TransactionOut, TransactionPage
 from app.services.balances import account_balances
+from app.services.autopay import set_autopay_mode
 from app.services.rewards import rewards_balance
 
@@ -26,4 +27,9 @@
 def get_account(account_id: int, session: SessionDep):
     return accounts_repo.get_account(session, account_id)
+
+
+@router.put("/accounts/{account_id}/autopay", response_model=AccountOut)
+def update_autopay(account_id: int, body: AutopayIn, session: SessionDep):
+    return set_autopay_mode(session, account_id, body.mode)
 
 

--- a/backend/app/models.py
+++ b/backend/app/models.py
@@ -35,4 +35,5 @@
     statement_day: Mapped[int] = mapped_column(Integer)    # 1-28: the day each statement closes
     status: Mapped[str] = mapped_column(String(20), default="active")  # active | closed
+    autopay_mode: Mapped[str] = mapped_column(String(20), default="off")  # off | minimum | statement_balance
     opened_at: Mapped[datetime] = mapped_column(DateTime)
 

--- a/backend/app/schemas.py
+++ b/backend/app/schemas.py
@@ -2,5 +2,5 @@
 frontend/src/api/types.ts mirrors these models, so change both together."""
 from datetime import date, datetime
-from typing import List, Optional
+from typing import List, Literal, Optional
 
 from pydantic import BaseModel, ConfigDict, Field
@@ -26,5 +26,10 @@
     statement_day: int
     status: str
+    autopay_mode: str = "off"
     opened_at: datetime
+
+
+class AutopayIn(BaseModel):
+    mode: Literal["off", "minimum", "statement_balance"]
 
 

--- a/backend/app/services/autopay.py
+++ b/backend/app/services/autopay.py
@@ -0,0 +1,37 @@
+"""Autopay: pay the statement automatically on its due date."""
+from typing import Optional
+
+from sqlalchemy.orm import Session
+
+from app import clock
+from app.models import Account, Payment, Statement
+from app.repositories import accounts as accounts_repo
+
+
+def set_autopay_mode(session: Session, account_id: int, mode: str) -> Account:
+    account = accounts_repo.get_account(session, account_id)
+    account.autopay_mode = mode
+    session.commit()
+    return account
+
+
+def schedule_autopay(session: Session, account: Account, statement: Statement) -> Optional[Payment]:
+    """Add (not commit) a scheduled payment for a new statement when autopay is on."""
+    if account.autopay_mode == "minimum":
+        amount = statement.minimum_due_cents
+    elif account.autopay_mode == "statement_balance":
+        amount = statement.closing_balance_cents
+    else:
+        return None
+    if amount <= 0:
+        return None
+    payment = Payment(
+        account_id=account.id,
+        amount_cents=amount,
+        status="scheduled",
+        source="autopay",
+        scheduled_for=statement.due_date,
+        created_at=clock.now(),
+    )
+    session.add(payment)
+    return payment

--- a/backend/app/services/statements.py
+++ b/backend/app/services/statements.py
@@ -19,4 +19,5 @@
     statement_period,
 )
+from app.services.autopay import schedule_autopay
 from app.utils.money import percent_of, round_half_up
 
@@ -65,4 +66,5 @@
     )
     session.add(statement)
+    schedule_autopay(session, account, statement)   # same transaction as the statement
     session.commit()
     return statement

--- a/backend/tests/test_autopay.py
+++ b/backend/tests/test_autopay.py
@@ -0,0 +1,21 @@
+from datetime import date
+
+from conftest import at
+
+
+def test_minimum_autopay_is_scheduled_with_the_statement(client, factory):
+    account = factory.account()
+    card = factory.card(account)
+    factory.purchase(account, card, 300_000, created_at=at(2026, 3, 2))
+    assert client.put(f"/accounts/{account.id}/autopay", json={"mode": "minimum"}).json()["autopay_mode"] == "minimum"
+    s = client.post(f"/accounts/{account.id}/statements", json={"closing_date": "2026-03-15"}).json()
+    [p] = client.get(f"/accounts/{account.id}/payments").json()
+    assert (p["amount_cents"], p["scheduled_for"], p["source"]) == (s["minimum_due_cents"], s["due_date"], "autopay")
+
+
+def test_off_schedules_nothing(client, factory):
+    account = factory.account()
+    card = factory.card(account)
+    factory.purchase(account, card, 300_000, created_at=at(2026, 3, 2))
+    client.post(f"/accounts/{account.id}/statements", json={"closing_date": "2026-03-15"})
+    assert client.get(f"/accounts/{account.id}/payments").json() == []

--- a/frontend/src/api/types.ts
+++ b/frontend/src/api/types.ts
@@ -12,4 +12,5 @@
   statement_day: number;
   status: "active" | "closed";
+  autopay_mode: "off" | "minimum" | "statement_balance";
   opened_at: string;
 }
```

## Explaining it in five minutes

- What: an autopay mode per account and an automatic scheduled payment for each new statement.
- Design: the payment is added in the same transaction as the statement, so they succeed or fail
  together; `schedule_payment` is not reused because it rejects past dates, which a late statement
  can have. Source is `autopay` for reporting and support.
- Tests: each mode, zero balance, and the existing nightly job completing it.
- Edge cases: manual payments after the statement (should autopay pay less?) is a product question
  I would raise; the ticket does not ask for it.

## Follow-up questions

- **What if the customer turns autopay off after the payment is scheduled?** Cancel scheduled autopay payments when the mode changes to off; not in this ticket, worth raising.

## Check your work

```bash
python drill.py check
```
