# FEAT-03: Buy X, get Y free promotions

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

Merchandising wants "buy 2 packs of socks, get the 3rd free".

## Requirements
1. Add a promotion type `bogo` with fields `sku`, `buy` and `get`: for every complete group of
   `buy + get` units of that SKU in the cart, `get` units are free (at the SKU's unit price).
   Examples with buy 2 get 1 on $18.00 socks: 3 packs -> $18.00 off; 5 packs -> $18.00 off;
   6 packs -> $36.00 off; 2 packs -> nothing.
2. Add the coupon `SOCKS3FOR2` (buy 2, get 1 free on `SOCK-3PK`) to the seeded store.
3. Everything else in `docs/RULES.md` still applies (one coupon per cart, `minSubtotalCents`, no
   discount on shipping or tax; tax is on the discounted merchandise).

## Done when
- The new type works through the cart API, with tests; `npm test` and `npm run typecheck` pass.
