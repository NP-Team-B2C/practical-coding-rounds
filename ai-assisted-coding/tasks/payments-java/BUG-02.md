# BUG-02: Instant transfer fees are a cent short

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from finance)
> Fee income is slightly below our model. Example: an instant transfer of $823.00 should cost
> $12.35 (1.5% = $12.345, rounded half up). We charged $12.34. It does not happen on every
> transfer, and never on round amounts like $100.00.

## What should happen
See `docs/RULES.md`, "Fees".

## Done when
- Fees match the pricing rule for the example and for other amounts that end in a half cent.
- Minimum and maximum fees still apply.
- A regression test pins the finance example; `./mvnw test` passes.
