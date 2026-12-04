# BUG-07: Refunds look like charges in the web app

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** frontend

## Report (from customer support)
> Customers say refunds look like new charges on the Transactions page. A $25.00 refund from
> Outdoor Gear Co shows as "$25.00", exactly like a purchase. The API returns the refund with a
> negative amount, so the data looks right.

## What should happen
Credits (negative amounts) show with a minus sign, for example `-$25.00`, and use the credit
styling. Purchases are unchanged.

## Done when
- Refunds and other credits show a minus sign everywhere amounts are formatted.
- A unit test covers negative amounts; the existing frontend tests still pass.
