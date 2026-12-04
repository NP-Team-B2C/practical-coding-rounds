# Business rules

Product and finance own these rules. If the code and this page disagree, ask before you change
either one.

## Balances and available credit
- Posted balance = posted purchases - posted refunds/credits - completed payments.
- Pending holds = purchases that are authorized but not posted yet.
- Available credit = credit limit - posted balance - pending holds, never below zero.

## Authorizations
1. A repeated `auth_id` returns the original decision and never places a second hold.
2. The amount must be positive and the card must belong to the account (HTTP 422 otherwise).
3. Decline when the account is closed (`account_closed`), the card is closed (`card_closed`) or
   frozen (`card_frozen`), or the amount is more than available credit (`insufficient_credit`).
   A purchase of exactly the available credit is approved.
4. Unknown merchant categories are stored as `other`.

## Refunds
- Only posted purchases can be refunded. Refunds post immediately as negative amounts.
- The total refunded can never exceed the original purchase.
- Every refund request carries an `Idempotency-Key` header. Repeating a request with the same key
  returns the first refund (HTTP 200) and must not create another one. Reusing a key for a
  different purchase is a 409.

## Statements
- A statement closes on the account's `statement_day`. Its period runs from the day after the
  previous closing date through the closing date; both the first and the last day are included,
  whole days in UTC.
- Opening balance = the previous statement's closing balance (0 for the first statement).
- Closing balance = opening + purchases - credits - payments + interest + fees.
- Due date = period end + 25 days.
- Minimum due = the larger of $25 and (1% of the closing balance + interest + fees), but never
  more than the closing balance; 0 when nothing is owed.

## Interest
- Simplified method: interest is charged only on the part of the opening balance that was not
  paid during the period: unpaid = max(opening - payments in the period, 0).
- Interest = unpaid x APR x days in the period / 365, rounded half up to the cent. "Days in the
  period" counts every day from period start to period end, both included (28 to 31).
- No interest when the previous balance is paid in full during the period (grace period).

## Payments
- Payments must be positive and cannot be scheduled in the past.
- A payment dated today completes immediately; future payments complete when the nightly job
  (`POST /payments/run-due`) runs on or after their date.

## Disputes
- Only posted purchases can be disputed, within 60 days of posting, one open dispute at a time.

## Rewards
- Points = whole dollars of each posted purchase x multiplier: dining 3x, groceries 2x, all
  other categories 1x. Pending and declined purchases earn nothing.

## Pagination
- Pages are numbered from 1. `page_size` is 1-100 (default 20). `total_pages` is the number of
  pages needed to show every matching row (at least 1).
