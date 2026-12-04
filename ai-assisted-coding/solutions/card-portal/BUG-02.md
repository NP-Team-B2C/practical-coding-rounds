# BUG-02: Customers can spend past their credit limit: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`account_balances` in `backend/app/services/balances.py` computes available credit as
`credit_limit - posted` and leaves out `pending`. Pending holds are reported in the summary but
never subtracted, so both the portal and the authorization check (which calls the same function)
think the customer has more credit than they do.

## How to find it quickly

1. Restate: available = limit - posted - pending holds (BUSINESS_RULES.md).
2. Path: `api/authorizations.py` -> `services/authorization.py::_decline_reason` ->
   `services/balances.py::account_balances`. The summary endpoint uses the same function, so one
   fix serves both.
3. Reproduce: limit 50,000; authorize 40,000 (pending); authorize 20,000 -> approved (wrong).

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Trace how POST /authorizations decides insufficient_credit. List the functions involved, file by file, and quote the line that computes available credit."
2. "Write a failing test: $500 limit, a $400 pending hold, then a $300 authorization must be declined with insufficient_credit, and the summary must show $100 available. Run it."
3. "Fix available credit to subtract pending holds as docs/BUSINESS_RULES.md says. Don't touch the authorization rules themselves. Run the full backend suite."

## The change

```diff
--- a/backend/app/services/balances.py
+++ b/backend/app/services/balances.py
@@ -20,5 +20,5 @@
     posted = txn_repo.sum_posted(session, account.id) - payments_repo.completed_total(session, account.id)
     pending = txn_repo.sum_pending_purchases(session, account.id)
-    available = max(account.credit_limit_cents - posted, 0)
+    available = max(account.credit_limit_cents - posted - pending, 0)
     return Balances(
         credit_limit_cents=account.credit_limit_cents,
```

## A regression test

```python
def test_pending_hold_reduces_available_credit(client, factory):
    account = factory.account(credit_limit_cents=50_000)
    card = factory.card(account)
    assert auth(client, account, card, 40_000, "h-1")["approved"] is True
    second = auth(client, account, card, 30_000, "h-2")
    assert (second["approved"], second["reason"]) == (False, "insufficient_credit")
    assert client.get(f"/accounts/{account.id}/summary").json()["available_credit_cents"] == 10_000
```

## Explaining it in five minutes

- Symptom: approvals over the limit while a hold was pending; the portal overstated available credit.
- Root cause: available credit ignored pending holds in `services/balances.py`.
- Fix: subtract pending holds, as the business rules say. One function feeds both the summary and
  authorizations, so both are fixed.
- Evidence: the report reproduced as a test (fails before, passes after); posting a hold does not
  double count; full suite green.
- Why tests missed it: the summary test used only posted transactions and payments.

## Follow-up questions

- **Could posting a pending hold double count it?** No: posting moves the amount from pending to posted, and both sums filter on status. The test that posts a hold checks this.
- **What about pending refunds?** Refunds post immediately in this system, and the pending sum only counts purchases. If refunds ever went through a pending state, I would not credit them until they post.
- **How would you find accounts already over their limit?** Query accounts where posted + pending holds exceed the limit and send the list to the credit risk team; no automatic action.

## Traps

- Patching only the authorization check and leaving the summary wrong (or the reverse).
- Changing `max(..., 0)`: the floor is correct.

## Check your work

```bash
python drill.py check
```
