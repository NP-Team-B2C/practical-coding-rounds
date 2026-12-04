# BUG-01: Refund retries create duplicate refunds

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the payments operations team)
> A merchant's system timed out while sending us a $30.00 refund and sent the same request again
> with the same `Idempotency-Key`. The customer now has two $30.00 refunds on a $80.00 purchase.
> This has happened three times this week.

## What should happen
Read `docs/BUSINESS_RULES.md`, "Refunds". A repeated refund request with the same key must return
the refund created the first time and must not credit the account again.

## Done when
- A retry with the same key returns the original refund (same id, HTTP 200) and the balance is
  credited only once.
- Everything that already worked still works (partial refunds, limits, required header).
- You have a test that fails before your fix and passes after it.
- You can explain the root cause, the fix and how you know it works.
