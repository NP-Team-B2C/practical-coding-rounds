# BUG-05: Frozen cards still approve purchases: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`_decline_reason` in `backend/app/services/authorization.py` checks closed accounts, closed
cards and available credit, but has no check for `card.status == "frozen"`. Freezing works (the card
shows Frozen) but authorization never looks at it.

## How to find it quickly

1. Rules: BUSINESS_RULES.md lists `card_frozen` as a decline reason.
2. Path: `POST /authorizations` -> `services/authorization.py::authorize` -> `_decline_reason`.
3. Reproduce: freeze a card through the API, authorize, get `approved: true`.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read docs/BUSINESS_RULES.md (Authorizations) and backend/app/services/authorization.py. List each decline reason in the rules and say whether the code implements it."
2. "Write a failing test: freeze a card via POST /cards/{id}/freeze, then authorize on it; expect approved false, reason card_frozen and no pending hold. Then fix it and run the suite."

## The change

```diff
--- a/backend/app/services/authorization.py
+++ b/backend/app/services/authorization.py
@@ -78,4 +78,6 @@
     if card.status == "closed":
         return "card_closed"
+    if card.status == "frozen":
+        return "card_frozen"
     balances = account_balances(session, account)
     if amount_cents > balances.available_credit_cents:
```

## A regression test

```python
def test_frozen_card_is_declined(client, factory):
    account = factory.account()
    card = factory.card(account)
    client.post(f"/cards/{card.id}/freeze")
    body = auth(client, account, card, "f-1")
    assert (body["approved"], body["reason"]) == (False, "card_frozen")
```

## Explaining it in five minutes

- Symptom: purchases approved on a card the customer had frozen (a fraud exposure).
- Root cause: the decline rules never checked the frozen status.
- Fix: decline with `card_frozen` right after the closed-card check, before any balance work.
- Evidence: freeze/authorize/unfreeze/authorize test; other cards on the account unaffected.

## Follow-up questions

- **Where should the check go?** With the other card-status checks, before the credit check: it is cheaper and the reason is more accurate.
- **Would you also block refunds to a frozen card?** No: refunds credit the customer, and blocking them would hurt the customer the freeze is meant to protect.

## Traps

- Changing the freeze endpoint instead of authorization.
- Checking `status != 'active'` without keeping the specific reasons (closed vs frozen).

## Check your work

```bash
python drill.py check
```
