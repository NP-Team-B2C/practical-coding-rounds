# BUG-04: Changing a quantity in the cart adds to it

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the mobile app team)
> When a customer with 2 mugs in the cart changes the quantity to 3, the cart shows 5. Changing it
> to 1 then shows 6. Removing the line (quantity 0) works.

## What should happen
See `docs/RULES.md`, "Cart": `PUT /carts/:id/items/:sku` sets the quantity; `POST .../items` adds.

## Done when
- Setting a quantity replaces it; adding still increases it; 0 still removes the line.
- A regression test covers the report; existing tests still pass.
