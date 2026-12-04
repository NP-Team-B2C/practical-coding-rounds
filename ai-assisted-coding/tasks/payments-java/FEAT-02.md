# FEAT-02: Account statement for a date range

**Type:** feature  **Time:** about 25 minutes, then 5 minutes explaining  **Area:** backend

Customers want a statement for any date range.

## Requirements
1. `GET /accounts/{id}/statement?from=2026-06-01&to=2026-06-30` returns:
   `accountId, from, to, openingBalance, closingBalance, totalCredits, totalDebits, entries`.
   Money is a string with two decimals, like the rest of the API.
2. `entries`: the account's ledger entries created from `from` through `to` (whole UTC days, both
   included), oldest first, in the same shape as `/ledger`.
3. `openingBalance`: the balance at the start of `from`. If the account has no entries before
   `from`, use the balance just before its first entry; with no entries at all, the current balance.
4. `closingBalance` = opening + credits - debits.
5. `from` after `to` -> HTTP 422 `invalid_range`; unknown account -> 404.

## Done when
- The endpoint works as described, with tests; `./mvnw test` passes.
