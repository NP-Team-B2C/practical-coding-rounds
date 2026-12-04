# FEAT-04: Export transactions as CSV

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

Customers and their accountants want to download transactions for a date range.

## Requirements
1. `GET /accounts/{account_id}/transactions/export?start=2026-03-01&end=2026-03-31` returns a CSV
   file (`Content-Type: text/csv`) with header
   `Content-Disposition: attachment; filename="transactions-<account_id>-<start>-<end>.csv"`.
2. Columns, in this order: `date,merchant,category,amount,status,kind`.
   - `date`: the UTC date the transaction was created, as `YYYY-MM-DD`
   - `amount`: dollars with two decimals, negative for refunds, for example `42.50` and `-25.50`
3. Include every transaction created from `start` through `end` (both whole UTC days), except
   declined ones, oldest first.
4. Merchant names can contain commas and quotes; the file must still open correctly in a
   spreadsheet.
5. Errors (HTTP 422): `start` after `end` -> `invalid_range`; more than 366 days ->
   `range_too_long`. Unknown account -> 404.

## Done when
- The endpoint works as described, with tests. Existing tests still pass.
