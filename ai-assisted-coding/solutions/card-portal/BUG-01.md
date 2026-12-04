# BUG-01: Refund retries create duplicate refunds: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`refund_transaction` in `backend/app/services/refunds.py` looks up an earlier refund with
`find_by_idempotency_key(session, key, status="pending")`. Refunds are created already `posted`, so
the lookup never finds the first refund and every retry creates a new one. The `status` filter
was probably copied from code that dealt with pending holds.

## How to find it quickly

1. Restate the rule: same key, same refund, no second credit (BUSINESS_RULES.md, "Refunds").
2. Find the path: `api/refunds.py` -> `services/refunds.py::refund_transaction` ->
   `repositories/transactions.py::find_by_idempotency_key`.
3. Reproduce first: a test that posts the same refund twice with one key and asserts one refund.
   It fails with two refunds and a second HTTP 201.
4. Read the lookup line: what does a refund's `status` look like when it is created? (`posted`.)

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read docs/BUSINESS_RULES.md (Refunds) and backend/app/services/refunds.py. Explain how a retried refund request with the same Idempotency-Key is supposed to be handled. Don't change any code yet."
2. "Write a failing pytest in backend/tests/test_refunds.py that posts the same refund twice with the same Idempotency-Key and asserts the second call returns the same refund id with HTTP 200 and the balance is credited once. Run it and show me the failure."
3. "The lookup filters on status='pending' but refunds are created as 'posted'. Make the smallest change that fixes the idempotency lookup, keep the 409 for a key reused on another purchase, then run the whole backend suite and paste the summary."

## The change

```diff
--- a/backend/app/services/refunds.py
+++ b/backend/app/services/refunds.py
@@ -22,5 +22,5 @@
         raise ValidationFailed("the Idempotency-Key header is required", code="idempotency_key_required")
 
-    existing = txn_repo.find_by_idempotency_key(session, idempotency_key, status="pending")
+    existing = txn_repo.find_by_idempotency_key(session, idempotency_key)
     if existing is not None:
         if existing.original_txn_id != original_id:
```

## A regression test

```python
def test_retry_with_same_key_returns_first_refund(client, factory):
    account = factory.account()
    card = factory.card(account)
    purchase = factory.purchase(account, card, 8_000)
    first = refund(client, purchase.id, 3_000, "same-key")
    retry = refund(client, purchase.id, 3_000, "same-key")
    assert (first.status_code, retry.status_code) == (201, 200)
    assert retry.json()["id"] == first.json()["id"]
    assert client.get(f"/accounts/{account.id}/summary").json()["posted_balance_cents"] == 5_000
```

## Explaining it in five minutes

- Symptom: a merchant retry with the same Idempotency-Key created a second refund and a double credit.
- Root cause: the idempotency lookup only searched *pending* transactions; refunds are posted at
  creation, so the earlier refund was never found.
- Fix: one line, look the key up regardless of status. The existing check that rejects a key reused
  for another purchase now works again too (it was silently broken by the same filter).
- Evidence: a failing test first, then green; full suite green; second call returns 200 with the same id.
- Risk and follow-ups: two retries arriving at the same moment could still both miss the lookup.
  A unique index on `idempotency_key` (and handling the integrity error) closes that race.

## Follow-up questions

- **Why did the existing tests not catch it?** They only sent each key once. Nothing exercised a retry, so the filter never mattered.
- **Is your fix safe under concurrency?** Not fully: two simultaneous requests can both see no earlier refund. A unique constraint on idempotency_key, catching the IntegrityError and returning the stored refund, makes it safe.
- **Should the key be scoped per purchase?** The current rule treats keys as global and returns 409 when a key is reused for another purchase. Scoping keys per merchant or per client is a reasonable design, but it changes the contract, so I would ask the owning team first.

## Traps

- Deleting the 409 branch or the status check elsewhere 'to be safe'. Only the lookup is wrong.
- Letting the agent 'fix' the test by expecting 201 on the retry.
- Adding a second lookup by amount and purchase id. That is not what idempotency means: two genuine $30 refunds on one purchase are legal with different keys.

## Check your work

```bash
python drill.py check
```
