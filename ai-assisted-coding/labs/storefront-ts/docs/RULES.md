# Store rules

Owned by the merchandising and finance teams. Ask before changing a rule.

## Pricing (the order of operations matters)
1. Line total = unit price x quantity. Subtotal = sum of line totals (the merchandise subtotal).
2. Shipping: $5.99 per order, free when the merchandise subtotal is **$50.00 or more** (before
   discounts). An empty cart has no shipping.
3. Discount from the cart's coupon (at most one coupon):
   - `percent`: that percent of the merchandise subtotal, or only of lines in the coupon's
     `category` when it has one. Rounded half up to the cent.
   - `fixed`: that amount off, never more than the merchandise subtotal.
   - `minSubtotalCents`: no discount unless the merchandise subtotal reaches it.
   - **Coupons never discount shipping or tax.**
4. Tax: the shipping state's rate (config.ts) on merchandise after the discount. Shipping is not
   taxed. Rounded half up to the cent.
5. Total = subtotal - discount + shipping + tax.

## Cart
- Quantities are whole numbers from 1 to 20 per line.
- Adding a SKU that is already in the cart increases its quantity.
- Setting a quantity replaces it (`PUT /carts/:id/items/:sku`); 0 removes the line.

## Inventory and checkout
- Checkout needs at least one line and a shipping state.
- Checkout is all or nothing: if any line asks for more units than are available, the checkout
  fails with `out_of_stock` and **no stock changes**. Otherwise every line's stock is reduced.

## Orders
- New orders are `placed`. The warehouse marks them `shipped`.
