# BUG-03: The daily limit never resets

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from customer support)
> A customer with a $1,000.00 daily limit sent $900.00 on Monday evening. On Tuesday morning a
> $900.00 transfer was refused with "daily_limit_exceeded". Customers say the limit seems to
> remember everything they ever sent.

## What should happen
See `docs/RULES.md`, "Transfers", rule 4: only today's completed transfers count, where today is
the UTC calendar day.

## Done when
- Transfers from earlier days do not count; the limit still applies within a day.
- A regression test covers the report, including a transfer just before and just after midnight
  UTC; `./mvnw test` passes.
