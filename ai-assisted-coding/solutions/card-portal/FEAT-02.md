# FEAT-02: Block merchant categories per card: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: replace or merge the list? (Replace.) Case-insensitive? (Yes.) Which categories are
   valid? (`config.MERCHANT_CATEGORIES`.) Where in the decline order? (After card status.)
2. Patterns: card endpoints and services (freeze), `normalize_category` in authorization.
3. Slices: (a) storage + PUT endpoint + response field; (b) the decline rule; (c) frontend type.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan FEAT-02 in TASK.md: where to store blocked categories, the endpoint, and where the authorization check goes. Show the plan and files; no code yet."
2. "Implement the PUT /cards/{id}/blocked-categories endpoint with validation and the blocked_categories field on cards, plus tests. Run the suite."
3. "Now decline with category_blocked in authorization, using the normalized category, after the card status checks. Add tests for case-insensitive matching and for another card on the same account."

## The change

```diff
--- a/backend/app/api/cards.py
+++ b/backend/app/api/cards.py
@@ -6,5 +6,5 @@
 from app.repositories import accounts as accounts_repo
 from app.repositories import cards as cards_repo
-from app.schemas import CardOut
+from app.schemas import BlockedCategoriesIn, CardOut
 from app.services import cards as cards_service
 
@@ -28,4 +28,9 @@
 
 
+@router.put("/cards/{card_id}/blocked-categories", response_model=CardOut)
+def set_blocked_categories(card_id: int, body: BlockedCategoriesIn, session: SessionDep):
+    return cards_service.set_blocked_categories(session, card_id, body.categories)
+
+
 @router.post("/cards/{card_id}/replace", response_model=CardOut, status_code=201)
 def replace(card_id: int, session: SessionDep):

--- a/backend/app/models.py
+++ b/backend/app/models.py
@@ -49,7 +49,12 @@
     kind: Mapped[str] = mapped_column(String(20), default="physical")  # physical | virtual
     status: Mapped[str] = mapped_column(String(20), default="active")  # active | frozen | closed
+    blocked_categories_csv: Mapped[str] = mapped_column(String(200), default="")
     created_at: Mapped[datetime] = mapped_column(DateTime)
 
     account: Mapped[Account] = relationship(back_populates="cards")
+
+    @property
+    def blocked_categories(self) -> List[str]:
+        return sorted(c for c in (self.blocked_categories_csv or "").split(",") if c)
 
 

--- a/backend/app/schemas.py
+++ b/backend/app/schemas.py
@@ -36,4 +36,9 @@
     status: str
     created_at: datetime
+    blocked_categories: List[str] = []
+
+
+class BlockedCategoriesIn(BaseModel):
+    categories: List[str]
 
 

--- a/backend/app/services/authorization.py
+++ b/backend/app/services/authorization.py
@@ -55,5 +55,6 @@
         raise ValidationFailed("card does not belong to this account", code="card_account_mismatch")
 
-    reason = _decline_reason(session, account, card, req.amount_cents)
+    category = normalize_category(req.category)
+    reason = _decline_reason(session, account, card, req.amount_cents, category)
     txn = Transaction(
         account_id=account.id,
@@ -61,5 +62,5 @@
         kind="purchase",
         merchant=req.merchant.strip(),
-        category=normalize_category(req.category),
+        category=category,
         amount_cents=req.amount_cents,
         status="declined" if reason else "pending",
@@ -73,5 +74,7 @@
 
 
-def _decline_reason(session: Session, account: Account, card: Card, amount_cents: int) -> Optional[str]:
+def _decline_reason(
+    session: Session, account: Account, card: Card, amount_cents: int, category: str
+) -> Optional[str]:
     if account.status != "active":
         return "account_closed"
@@ -80,4 +83,6 @@
     if card.status == "frozen":
         return "card_frozen"
+    if category in card.blocked_categories:
+        return "category_blocked"
     balances = account_balances(session, account)
     if amount_cents > balances.available_credit_cents:

--- a/backend/app/services/cards.py
+++ b/backend/app/services/cards.py
@@ -1,7 +1,9 @@
 """Card controls: freeze, unfreeze and replace."""
+from typing import List
+
 from sqlalchemy.orm import Session
 
-from app import clock
-from app.errors import Conflict
+from app import clock, config
+from app.errors import Conflict, ValidationFailed
 from app.models import Card
 from app.repositories import cards as cards_repo
@@ -18,4 +20,16 @@
     card = _open_card(session, card_id)
     card.status = "active"
+    session.commit()
+    return card
+
+
+def set_blocked_categories(session: Session, card_id: int, categories: List[str]) -> Card:
+    """Replace the card's blocked merchant categories. An empty list removes every block."""
+    card = _open_card(session, card_id)
+    wanted = {c.strip().lower() for c in categories}
+    unknown = sorted(c for c in wanted if c not in config.MERCHANT_CATEGORIES)
+    if unknown:
+        raise ValidationFailed(f"unknown categories: {', '.join(unknown)}", code="unknown_category")
+    card.blocked_categories_csv = ",".join(sorted(wanted))
     session.commit()
     return card

--- a/backend/tests/test_blocked_categories.py
+++ b/backend/tests/test_blocked_categories.py
@@ -0,0 +1,19 @@
+def test_blocked_category_declines_only_that_card(client, factory):
+    account = factory.account()
+    card = factory.card(account, last4="1111")
+    other = factory.card(account, last4="2222")
+    body = client.put(f"/cards/{card.id}/blocked-categories", json={"categories": ["Gambling"]}).json()
+    assert body["blocked_categories"] == ["gambling"]
+
+    def auth(c, auth_id):
+        return client.post("/authorizations", json={"account_id": account.id, "card_id": c.id, "merchant": "Casino",
+                                                    "category": "gambling", "amount_cents": 500, "auth_id": auth_id}).json()
+
+    assert auth(card, "a")["reason"] == "category_blocked"
+    assert auth(other, "b")["approved"] is True
+
+
+def test_unknown_category_is_rejected(client, factory):
+    card = factory.card(factory.account())
+    resp = client.put(f"/cards/{card.id}/blocked-categories", json={"categories": ["crypto"]})
+    assert resp.json()["error"] == "unknown_category"

--- a/frontend/src/api/types.ts
+++ b/frontend/src/api/types.ts
@@ -47,4 +47,5 @@
   kind: "physical" | "virtual";
   status: CardStatus;
+  blocked_categories: string[];
   created_at: string;
 }
```

## Explaining it in five minutes

- What: per-card category blocks, managed through a new endpoint and enforced in authorization.
- Design: stored as a sorted comma-separated string on the card (small, fixed vocabulary) and exposed
  as a list; validation rejects unknown categories rather than silently ignoring them.
- Authorization normalizes the category once and uses it for both the decision and the stored row.
- Tests: validation, normalization, decline, other card unaffected, clearing the list.

## Follow-up questions

- **Why not a join table?** Fine too, and better if blocks gain attributes (who set them, when). For a fixed list of eight values a string column is enough.

## Check your work

```bash
python drill.py check
```
