# FEAT-02: Low-stock report for the warehouse

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

The warehouse wants a reorder list.

## Requirements
1. `GET /admin/inventory/low-stock?threshold=5` returns `[{sku, name, available}]` for **active**
   products with `available` at or below the threshold.
2. Sort by `available` (fewest first), then by SKU.
3. `threshold` is optional (default 5) and must be a whole number from 0 to 1000; anything else is
   HTTP 422 with error code `invalid_threshold`.

## Done when
- The endpoint works as described, with tests; `npm test` and `npm run typecheck` pass.
