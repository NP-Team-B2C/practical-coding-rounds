# BUG-03: Purchases on the closing date land on the next statement

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from customer support)
> A customer whose statement closes on the 15th bought groceries on March 15 in the afternoon. The
> purchase is missing from her March statement and shows up on April's instead. She was also
> charged interest on the April statement she did not expect. Payments made on the 15th seem to
> behave the same way.

## What should happen
See `docs/BUSINESS_RULES.md`, "Statements": both the first and the last day of a period belong to
that period, as whole days in UTC.

## Done when
- Purchases and payments posted at any time on the closing date are on that statement, and
  nothing from the next day is.
- A regression test covers the boundary; existing tests still pass.
