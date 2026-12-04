# BUG-06: Customers cannot reach their oldest transactions

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** full stack

## Report (from customer support)
> A customer with 45 transactions says the Transactions page stops at "Page 2 of 2" and the
> January purchases she needs for a dispute are nowhere to be found. A customer with 40
> transactions does not have the problem.

## What should happen
Every transaction can be reached through the pages. See `docs/BUSINESS_RULES.md`, "Pagination".

## Done when
- The page count is right for lists of any length, including an empty list and exact multiples
  of the page size.
- You found where the problem is (frontend, API or database) and can say how you narrowed it down.
- A regression test covers it; existing tests still pass.
