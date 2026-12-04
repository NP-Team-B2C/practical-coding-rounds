# FEAT-02: Member tiers from the last 12 months of spend

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Requirements
1. `GET /members/{id}/tier` returns
   `{"memberId", "tier", "spend12mCents", "nextTier", "centsToNextTier"}`.
2. Spend = the amounts of the member's processed purchases dated within the last 365 days,
   today included (UTC): a purchase dated exactly 365 days ago no longer counts. Retried
   (duplicate) purchases count once.
3. Tiers: `standard` below $5,000.00; `silver` from $5,000.00; `gold` from $15,000.00.
4. `nextTier` is the next tier up (`null` for gold) and `centsToNextTier` the spend still needed
   (0 for gold). Unknown member: 404.

## Done when
- The endpoint works as described, with tests; `go test ./...` and `go vet ./...` pass.
