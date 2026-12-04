# FEAT-06: Monthly spending insights

**Type:** feature  **Time:** about 25 minutes, then 5 minutes explaining  **Area:** backend

Product wants a "Where did my money go?" panel. Build the API for it.

## Requirements
1. `GET /accounts/{account_id}/insights?month=2026-02` returns:
   ```json
   {"month": "2026-02", "total_spend_cents": 50000,
    "by_category": [{"category": "groceries", "spend_cents": 30000, "share_pct": 60.0}],
    "top_merchants": [{"merchant": "Trader Joe's", "spend_cents": 30000}]}
   ```
2. Spend is net: posted purchases minus posted refunds, for transactions posted in that calendar
   month (UTC). Pending and declined transactions do not count.
3. `by_category`: categories with net spend above 0, highest spend first, ties by category name.
   `share_pct` = share of `total_spend_cents`, rounded half up to one decimal place.
4. `top_merchants`: the three merchants with the highest net spend (above 0), ties by name.
5. A month with no spend returns `total_spend_cents: 0` and empty lists. A malformed month (for
   example `2026-13` or `Feb`) is HTTP 422 with error code `invalid_month`. Unknown account: 404.

## Done when
- The endpoint works as described, with tests. Existing tests still pass.
