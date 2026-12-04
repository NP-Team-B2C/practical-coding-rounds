# FEAT-01: Daily spending limit per card

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

Cardholders want to cap how much each card can spend per day (for example a virtual card used for
subscriptions, or a card given to a family member).

## Requirements
1. `PUT /cards/{card_id}/limits` with body `{"daily_limit_cents": 50000}` sets the limit and returns
   the card. `{"daily_limit_cents": null}` removes it.
2. The limit must be more than 0 and no more than the account's credit limit; otherwise HTTP 422
   with error code `invalid_limit`. Closed cards cannot be changed (409, as for freezing).
3. Cards in API responses (including `GET /accounts/{id}/cards`) include `daily_limit_cents`, which
   is `null` when there is no limit.
4. When authorizing a purchase on a card that has a limit: if today's approved purchases on that
   card plus the new amount would exceed the limit, decline with reason `daily_limit_exceeded`.
   - "Today" is the current UTC calendar day, by when the purchase was authorized.
   - Approved means pending or posted. Declined attempts do not count. Other cards do not count.
   - Reaching the limit exactly is allowed.
   - Check the daily limit after the card status checks and before available credit.

## Done when
- The endpoint, validation and authorization rule work as described, with tests.
- Existing tests still pass.
