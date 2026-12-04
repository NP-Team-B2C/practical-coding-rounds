# REVIEW-01: the assistant's fix for BUG-01 (refund retries)

**What the candidate asked:** "Fix BUG-01 in TASK.md: retried refunds with the same
Idempotency-Key create a second refund. Run the tests."

**What the assistant said:** "Found it. Duplicate refunds happen when the merchant retries the same
amount. I now detect an earlier refund of the same amount on the same purchase and return it. All
53 tests pass."

```diff
--- a/backend/app/services/refunds.py
+++ b/backend/app/services/refunds.py
@@ -8,6 +8,8 @@
 from typing import Tuple
 
+from sqlalchemy import select
 from sqlalchemy.orm import Session
 
 from app import clock
@@ -24,11 +26,14 @@ def refund_transaction(
     if not idempotency_key:
         raise ValidationFailed("the Idempotency-Key header is required", code="idempotency_key_required")
 
-    existing = txn_repo.find_by_idempotency_key(session, idempotency_key, status="pending")
-    if existing is not None:
-        if existing.original_txn_id != original_id:
-            raise Conflict("this Idempotency-Key was already used for another transaction", code="idempotency_key_reused")
-        return existing, False
+    # A retry is a second refund of the same amount on the same purchase.
+    existing = session.scalars(
+        select(Transaction).where(
+            Transaction.original_txn_id == original_id,
+            Transaction.amount_cents == -amount_cents,
+        )
+    ).first()
+    if existing is not None:
+        return existing, False
 
     original = txn_repo.get_transaction(session, original_id)
```

**Your review:** list the problems, then approve or request changes.
