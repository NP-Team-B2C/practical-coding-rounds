# BUG-01: No points at gas stations and pharmacies

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the rewards team)
> Members are complaining that fuel and pharmacy purchases earn no points at all. Dining, travel
> and grocery purchases look right. A $60.50 fill-up earned 0 points; it should earn 60.

## What should happen
See `docs/RULES.md`, "Earning": categories without a bonus earn 1 point per dollar.

## Done when
- Every category earns at least the base rate; bonus categories are unchanged.
- A regression test covers the report; `go test ./...` and `go vet ./...` pass.
