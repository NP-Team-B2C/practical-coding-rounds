# BUG-02: Expired points can be used on the expiry date

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from finance)
> Points earned on 2025-03-15 still showed in members' balances all day on 2026-03-15 and
> disappeared on 2026-03-16. Our terms say they cannot be used on 2026-03-15.

## What should happen
See `docs/RULES.md`, "Expiry".

## Done when
- Points are usable through the day before the expiry date and not on it.
- A regression test pins the boundary; `go test ./...` passes.
