# BUG-05: Frozen cards still approve purchases

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the fraud operations team)
> A customer froze her physical card in the app after losing her wallet. Two hours later a $12.00
> coffee purchase on that card was approved. The card shows as "Frozen" in the app.

## What should happen
See `docs/BUSINESS_RULES.md`, "Authorizations". A frozen card is declined with reason
`card_frozen`; unfreezing it makes it work again. Other cards on the account are not affected.

## Done when
- Purchases on a frozen card are declined with the right reason and place no hold.
- A regression test covers it; existing tests still pass.
