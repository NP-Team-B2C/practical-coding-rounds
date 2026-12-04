# BUG-03: Stock disappears after failed checkouts

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the warehouse)
> Our physical count of mugs is 25, but the system says 23 and no mug order was placed. The only
> activity was a customer whose checkout failed because the sea salt candles were out of stock.
> Her cart had 2 mugs, a pack of socks and 3 candles.

## What should happen
See `docs/RULES.md`, "Inventory and checkout": checkout is all or nothing.

## Done when
- A checkout that fails for stock changes no stock at all; a successful one reduces every line.
- A regression test reproduces the warehouse report; existing tests still pass.
