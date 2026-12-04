# BUG-01: Customers cannot send their whole balance

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from customer support)
> A customer with exactly $250.00 tried to move all of it to her savings account and got
> "insufficient_funds". Sending $249.99 worked. Another customer with $101.50 could not send $100.00
> instantly, even though the fee is $1.50.

## What should happen
See `docs/RULES.md`, "Transfers", rule 3.

## Done when
- A customer can send exactly their balance (including the instant fee); one cent more is refused.
- A regression test covers both cases from the report; `./mvnw test` passes.
