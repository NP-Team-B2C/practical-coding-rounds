# REVIEW-02 answer key: request changes

1. **Wrong check order:** the limit check runs after the credit check, so an over-limit purchase on
   a card with little credit is declined as `insufficient_credit`. The ticket says daily limit first.
2. **Counts the wrong transactions:** no status filter, so declined attempts use up the limit; no
   `kind` filter, so refunds (negative) quietly raise it. The ticket says pending and posted
   purchases only.
3. **Wrong clock and time zone:** `datetime.now()` is local server time, not UTC, and bypasses
   `app.clock`, so tests cannot freeze it and "today" moves with the server's zone. No upper bound
   either: `created_at >= midnight` is fine, but the day must be the UTC day.
4. **Validation gaps:** no maximum (the ticket says at most the account's credit limit) and no 409
   for closed cards. Validation lives in the route instead of a service like freeze/unfreeze.
5. **Unrelated change:** the `normalize_category` "tidy-up" now crashes on `None` (`None.strip()`),
   which the old code handled. Out of scope changes like this should be reverted.
6. **Contract:** `frontend/src/api/types.ts` was not updated for the new field.
7. **It cannot have passed as shown:** `api/cards.py` now uses `CardLimitsIn` and `ValidationFailed`,
   but the diff adds no imports for them. Ask to see the command and its output; "tests pass" has to
   be shown, not stated.

What to say: "Good shape, but I'd like the check moved before available credit, the sum limited to
today's UTC pending and posted purchases using app.clock, the validation from the ticket in the
service, the normalize_category change reverted, and tests for declines, yesterday, other cards and
the exact limit."
