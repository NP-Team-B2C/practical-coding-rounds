# BUG-04: Statement interest is lower than finance expects

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from finance reconciliation)
> Our model and the portal disagree on interest for every account that carries a balance. Example:
> a $1,000.00 unpaid balance at 24% APR for the period February 16 to March 15 should be charged
> $18.41. The March statement shows $17.75. The difference is always small and always in the
> customer's favour.

## What should happen
See `docs/BUSINESS_RULES.md`, "Interest".

## Done when
- Interest matches the finance example exactly, and 30- and 31-day periods are also right.
- A test pins the example from the report.
- You can explain the root cause and why the existing tests missed it.
