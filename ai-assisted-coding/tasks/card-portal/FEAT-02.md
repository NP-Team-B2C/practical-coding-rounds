# FEAT-02: Block merchant categories per card

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

Customers want to block whole merchant categories on a card, for example gambling on a card used
by a teenager, or travel on a card that should never be used abroad.

## Requirements
1. `PUT /cards/{card_id}/blocked-categories` with body `{"categories": ["gambling", "travel"]}`
   replaces the card's blocked categories and returns the card. An empty list removes all blocks.
2. Categories are matched case-insensitively and ignoring surrounding spaces. Each must be one of
   `config.MERCHANT_CATEGORIES`; otherwise HTTP 422 with error code `unknown_category`. Closed cards
   cannot be changed (409).
3. Cards in API responses include `blocked_categories`: a sorted list without duplicates, empty
   when nothing is blocked.
4. Authorizing a purchase whose (normalized) category is blocked on that card is declined with
   reason `category_blocked`. Check this after the card status checks and before available credit.
   Other cards on the account are not affected.

## Done when
- The endpoint, validation and authorization rule work as described, with tests.
- Existing tests still pass.
