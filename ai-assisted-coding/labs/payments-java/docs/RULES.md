# Transfer rules

Owned by the payments product team. Ask before changing a rule.

## Transfers
Checked in this order:
1. `Idempotency-Key` header is required. Repeating a request with the same key and the same body
   returns the original transfer (HTTP 200) and moves no money. The same key with a different
   body is a 409 `idempotency_conflict`.
2. Amount is positive with at most two decimals (`invalid_amount`); sender and receiver differ
   (`same_account`); both accounts exist (404) and are active (`account_not_active`).
3. The sender must have at least the amount plus the fee. **Sending the exact balance is allowed**
   (the balance may end at 0.00, never below) - otherwise 409 `insufficient_funds`.
4. Daily limit: the amounts of the sender's completed transfers created **today** (UTC calendar
   day), plus this amount, must not exceed the account's daily limit (`daily_limit_exceeded`).
   Fees do not count toward the limit.

## Fees
- Standard transfers are free.
- Instant transfers cost 1.5% of the amount, **rounded half up to the cent**, at least $0.25 and
  at most $15.00. The sender pays the fee on top of the amount; it is credited to `ACC-FEES`.

## Ledger
- Every balance change is a ledger entry (DEBIT or CREDIT, positive amount, balance after).
- A transfer writes: DEBIT sender (amount), DEBIT sender (fee, instant only), CREDIT fee account
  (fee), CREDIT receiver (amount).
