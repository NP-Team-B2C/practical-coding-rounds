# FEAT-03: Autopay

**Type:** feature  **Time:** about 25 minutes, then 5 minutes explaining  **Area:** backend

Customers want the portal to pay their statement automatically.

## Requirements
1. `PUT /accounts/{account_id}/autopay` with body `{"mode": "minimum"}` sets the account's autopay
   mode and returns the account. Modes: `off` (the default), `minimum`, `statement_balance`. Any
   other value is rejected with HTTP 422.
2. `GET /accounts/{account_id}` includes `autopay_mode`.
3. When a statement is generated for an account with autopay on, schedule a payment:
   - amount: the statement's minimum due (`minimum`) or its closing balance (`statement_balance`)
   - date: the statement's due date; status `scheduled`; `source` = `"autopay"`
   - no payment when the amount is 0 or less
4. The existing nightly job (`POST /payments/run-due`) completes autopay payments like any other.

## Done when
- Setting the mode and the scheduling rule work as described, with tests.
- Existing tests still pass.
- You can explain one edge case you thought about and what you decided.
