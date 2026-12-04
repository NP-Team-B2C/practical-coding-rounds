# Mock 1 interviewer notes (coach or practice partner only)

## Stage 1: what good looks like
Customers (control, safety, easy cancellation of subscriptions), merchants (fewer chargebacks,
but card-on-file failures when a VCN is deleted), fraud operations (fewer compromised-card cases,
fewer reissues), product (engagement), servicing (calls when a locked VCN declines). Metrics:
adoption, share of online spend on VCNs, fraud basis points on VCN vs plastic, false declines on
VCNs, servicing contacts per 1,000 VCN users. Strong candidates raise the customer cost of a wrong
decline, not only fraud.

## Stage 2: answer table
| # | Rules require | Code returns | Bug exposed |
|---|---|---|---|
| T1 | APPROVED, lock M100, spent 15.49 | APPROVED (locks the descriptor text) | none yet |
| T2 | MERCHANT_LOCKED | MERCHANT_LOCKED | none |
| T3 | APPROVED, spent 35.49 | APPROVED | none |
| T4 | APPROVED (same merchant ID), spent 40.49 | MERCHANT_LOCKED | lock compares descriptor text, not merchant ID |
| T5 | LIMIT_EXCEEDED (40.49 + 20 = 60.49 > 50) | APPROVED | limit checks the single amount, not the month's total |
| T6 | EXPIRED | APPROVED | month and year compared separately: January (1) is not > 11 |
| T7 | CARD_INACTIVE | APPROVED | only "deleted" is treated as inactive |

## Stage 3: bugs and fixes
1. `status == "deleted"` should be `status != "active"` (paused cards approve today: a customer who
   paused a VCN after a breach is still exposed).
2. Expiry: compare full dates; valid through the last day of the expiry month
   (`calendar.monthrange`). The current code compares month and year separately, so in any later
   year a month numbered at or below the expiry month (January to November here) still passes.
3. Merchant lock on `merchant_id`, not descriptor text (descriptors vary per transaction; wrongly
   declines a legitimate add-on).
4. Monthly limit must use `spent[month] + amount`.
5. Missing: positive-amount check. Also only set the lock when none exists.
Missing information a strong candidate asks about: zero-dollar or $1 account-verification
authorisations (do they lock the card?), refunds and reversals (do they reduce `spent`?), time zone
of `txn_date` (UTC vs cardholder local at month end), concurrent authorisations (two at once can
both pass the limit check: needs an atomic update).
Tests: one per rule boundary (last day of expiry month, first day after; exactly at the limit;
same merchant ID with a new descriptor; paused; deleted; zero amount).

## Stage 4: reference
See `solution/solution.py::authorize_recurring`. Edge cases: first charge, price rise just under
and over 10%, annual subscriptions (25-day gap fails: ask), free trial at $0 then first charge,
merchant ID change after acquisition.

## Stage 5: reveal on request
- Fraud rate on VCN spend: 2 basis points for all segments.
- Average fraudulent transaction: $210. Servicing cost per fraud case: $35.
- Run cost: $0.15 per active VCN user per month. One-time build already spent: $6.0M.
Results (`python solution/solution.py`):
- Weighted average baseline fraud rate on VCN spend: 11.86 bps (weights = VCN spend).
- Heavy online shoppers: VCN spend $2,025M, loss avoided $2.430M, servicing saved $0.405M,
  benefit $2.835M, run cost $0.540M, **net +$2.295M**.
- Subscription-focused: spend $960M, benefit $0.672M, run cost $0.900M, **net -$0.228M**.
- Occasional online: spend $216M, benefit $0.176M, run cost $0.720M, **net -$0.544M**.
- All segments: benefit $3.683M, run cost $2.160M, **net +$1.523M a year; payback 3.94 years** on $6M.
- Heavy online only: net +$2.295M, payback 2.61 years. Break-even run cost for that segment:
  $0.79 per user per month.

## Stage 6: what a strong recommendation says
Fraud savings alone justify VCNs for heavy online shoppers, not for every segment at today's run
cost. Recommend prioritising heavy online shoppers, cutting unit run cost (the per-user cost is the
lever for the other segments), and measuring the benefits not in the model (customer trust, spend
share, fewer reissues after merchant breaches, subscription control). Risks: false declines from
merchant-lock edge cases, servicing load, the concurrency bug. Next step: fix the four bugs before
any expansion; A/B test VCN prompts in the heavy segment with fraud bps and decline rate as metrics.

## Rubric (score 1 to 4 each)
Rule tracing accuracy; bug finding and fixes; the new method and its edge cases; arithmetic and
weighted average; questions about missing information; recommendation and stakeholder view;
communication (thinks aloud, checks back, adapts when new data arrives).
