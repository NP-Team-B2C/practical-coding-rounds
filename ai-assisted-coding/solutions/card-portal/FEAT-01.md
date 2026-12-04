# FEAT-01: Daily spending limit per card: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify (ask the interviewer): UTC day or local day? (UTC.) Do pending holds count? (Yes.)
   Declined attempts? (No.) Which check runs first? (Card status, then daily limit, then credit.)
2. Find the patterns to copy: card endpoints in `api/cards.py` + `services/cards.py` (freeze), the
   decline chain in `services/authorization.py::_decline_reason`, sums in `repositories/transactions.py`.
3. Slices: (a) column + schema + PUT endpoint with validation, tested; (b) the authorization rule,
   tested; (c) frontend type update.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read TASK.md, then show me where card endpoints, card services and authorization decline rules live. Propose a plan in 3 small steps with the files each step touches. Don't write code yet."
2. "Step 1 only: add daily_limit_cents to the Card model and CardOut, and PUT /cards/{id}/limits with the validation in TASK.md (follow the freeze endpoint's style). Add tests, run the suite, then stop."
3. "Step 2: in _decline_reason, after the card status checks, decline with daily_limit_exceeded when today's (UTC) pending+posted purchases on this card plus the amount exceed the limit. Put the sum in repositories/transactions.py. Add tests for: exact limit approved, other card ignored, yesterday ignored, declines ignored."

## The change

```diff
--- a/backend/app/api/cards.py
+++ b/backend/app/api/cards.py
@@ -6,5 +6,5 @@
 from app.repositories import accounts as accounts_repo
 from app.repositories import cards as cards_repo
-from app.schemas import CardOut
+from app.schemas import CardLimitsIn, CardOut
 from app.services import cards as cards_service
 
@@ -28,4 +28,9 @@
 
 
+@router.put("/cards/{card_id}/limits", response_model=CardOut)
+def set_limits(card_id: int, body: CardLimitsIn, session: SessionDep):
+    return cards_service.set_daily_limit(session, card_id, body.daily_limit_cents)
+
+
 @router.post("/cards/{card_id}/replace", response_model=CardOut, status_code=201)
 def replace(card_id: int, session: SessionDep):

--- a/backend/app/models.py
+++ b/backend/app/models.py
@@ -49,4 +49,5 @@
     kind: Mapped[str] = mapped_column(String(20), default="physical")  # physical | virtual
     status: Mapped[str] = mapped_column(String(20), default="active")  # active | frozen | closed
+    daily_limit_cents: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # None = no limit
     created_at: Mapped[datetime] = mapped_column(DateTime)
 

--- a/backend/app/repositories/transactions.py
+++ b/backend/app/repositories/transactions.py
@@ -55,4 +55,16 @@
 
 
+def sum_card_purchases_between(session: Session, card_id: int, start: datetime, end_exclusive: datetime) -> int:
+    """Approved (pending or posted) purchases on one card created in [start, end_exclusive)."""
+    stmt = select(func.coalesce(func.sum(Transaction.amount_cents), 0)).where(
+        Transaction.card_id == card_id,
+        Transaction.kind == "purchase",
+        Transaction.status.in_(("pending", "posted")),
+        Transaction.created_at >= start,
+        Transaction.created_at < end_exclusive,
+    )
+    return int(session.scalar(stmt))
+
+
 def posted_between(session: Session, account_id: int, start: datetime, end_exclusive: datetime) -> List[Transaction]:
     stmt = (

--- a/backend/app/schemas.py
+++ b/backend/app/schemas.py
@@ -36,4 +36,9 @@
     status: str
     created_at: datetime
+    daily_limit_cents: Optional[int] = None
+
+
+class CardLimitsIn(BaseModel):
+    daily_limit_cents: Optional[int] = None  # null removes the limit
 
 

--- a/backend/app/services/authorization.py
+++ b/backend/app/services/authorization.py
@@ -18,4 +18,5 @@
 from app.repositories import transactions as txn_repo
 from app.services.balances import account_balances
+from app.utils.dates import end_of_day_exclusive, start_of_day
 
 
@@ -80,4 +81,11 @@
     if card.status == "frozen":
         return "card_frozen"
+    if card.daily_limit_cents is not None:
+        today = clock.today()
+        spent_today = txn_repo.sum_card_purchases_between(
+            session, card.id, start_of_day(today), end_of_day_exclusive(today)
+        )
+        if spent_today + amount_cents > card.daily_limit_cents:
+            return "daily_limit_exceeded"
     balances = account_balances(session, account)
     if amount_cents > balances.available_credit_cents:

--- a/backend/app/services/cards.py
+++ b/backend/app/services/cards.py
@@ -1,7 +1,9 @@
 """Card controls: freeze, unfreeze and replace."""
+from typing import Optional
+
 from sqlalchemy.orm import Session
 
 from app import clock
-from app.errors import Conflict
+from app.errors import Conflict, ValidationFailed
 from app.models import Card
 from app.repositories import cards as cards_repo
@@ -18,4 +20,18 @@
     card = _open_card(session, card_id)
     card.status = "active"
+    session.commit()
+    return card
+
+
+def set_daily_limit(session: Session, card_id: int, daily_limit_cents: Optional[int]) -> Card:
+    """Set or clear (None) the most this card may spend per UTC calendar day."""
+    card = _open_card(session, card_id)
+    if daily_limit_cents is not None:
+        credit_limit = card.account.credit_limit_cents
+        if not 0 < daily_limit_cents <= credit_limit:
+            raise ValidationFailed(
+                f"daily limit must be between 1 and {credit_limit} cents (the credit limit)", code="invalid_limit"
+            )
+    card.daily_limit_cents = daily_limit_cents
     session.commit()
     return card

--- a/backend/tests/test_card_limits.py
+++ b/backend/tests/test_card_limits.py
@@ -0,0 +1,26 @@
+from datetime import timedelta
+
+from app import clock
+
+
+def auth(client, account, card, amount_cents, auth_id):
+    return client.post("/authorizations", json={
+        "account_id": account.id, "card_id": card.id, "merchant": "Store", "category": "other",
+        "amount_cents": amount_cents, "auth_id": auth_id}).json()
+
+
+def test_limit_round_trip_and_validation(client, factory):
+    account = factory.account(credit_limit_cents=100_000)
+    card = factory.card(account)
+    assert client.put(f"/cards/{card.id}/limits", json={"daily_limit_cents": 20_000}).json()["daily_limit_cents"] == 20_000
+    assert client.put(f"/cards/{card.id}/limits", json={"daily_limit_cents": 0}).json()["error"] == "invalid_limit"
+    assert client.put(f"/cards/{card.id}/limits", json={"daily_limit_cents": None}).json()["daily_limit_cents"] is None
+
+
+def test_limit_counts_only_todays_approved_spend_on_the_card(client, factory):
+    account = factory.account()
+    card = factory.card(account)
+    factory.purchase(account, card, 9_000, created_at=clock.now() - timedelta(days=1))
+    client.put(f"/cards/{card.id}/limits", json={"daily_limit_cents": 10_000})
+    assert auth(client, account, card, 10_000, "a")["approved"] is True
+    assert auth(client, account, card, 1, "b")["reason"] == "daily_limit_exceeded"

--- a/frontend/src/api/types.ts
+++ b/frontend/src/api/types.ts
@@ -47,4 +47,5 @@
   kind: "physical" | "virtual";
   status: CardStatus;
+  daily_limit_cents: number | null;
   created_at: string;
 }
```

## Explaining it in five minutes

- What: per-card daily limits, set through a new endpoint and enforced in authorization.
- Design: a nullable column on cards; validation in the service; one SQL sum over today's approved
  purchases on that card; the check sits after card status and before available credit.
- Tests: endpoint round trip and validation; boundary (exactly at the limit); exclusions (other
  cards, yesterday, declines); UTC midnight.
- Trade-offs: "today" is a UTC day; a customer-local day needs the customer's time zone. Two
  concurrent authorizations could both pass the check; the network serializes per card in practice,
  otherwise lock the card row.

## Follow-up questions

- **Why a column, not a separate table?** One optional value per card; a table only pays off if limits get history or several kinds (per-transaction, monthly).
- **What would you do with more time?** Show and edit the limit in the Cards page; migrate the database properly instead of recreating it.

## Check your work

```bash
python drill.py check
```
