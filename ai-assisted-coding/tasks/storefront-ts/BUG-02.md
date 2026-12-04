# BUG-02: A $50.00 order was charged shipping

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from customer support)
> Our banner says "Free shipping on orders of $50 or more". A customer with exactly $50.00 of
> merchandise (two mugs and a pack of socks) was charged $5.99 shipping.

## Done when
- Orders of exactly $50.00 of merchandise ship free, orders under it do not.
- A regression test covers the boundary; existing tests still pass.
