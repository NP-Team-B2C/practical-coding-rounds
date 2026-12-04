# BUG-03: Retried purchases earn double points

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the card platform team)
> During last night's network incident we retried a few thousand purchase events with the same
> purchase ids. Members who were affected now have double points for those purchases. The rewards
> API answered 201 to every retry instead of 200.

## What should happen
See `docs/RULES.md`, "Earning": a repeated purchase id for a member returns the first result and
earns nothing new.

## Done when
- Retries return the first result with `duplicate: true` and do not change the balance.
- The same purchase id for a different member still earns normally.
- A regression test covers it; `go test ./...` passes.
