# TDD kata: coupon engine

An online store needs the function that prices a cart when the customer enters coupon codes.
Build it test first, as a pair: one of you writes a failing test, the other makes it pass, you
refactor together, then swap (the ping-pong routine in Chapter 9 of the guide).

There is no starter code and no test file. That is the point: choosing the next test is half of
the exercise. Use any language and its usual test runner (pytest or unittest, node:test or
Vitest, JUnit, `go test`).

## The rules

`cart_total(items, coupons)` returns what the customer pays, in cents.

- `items` is a list of line items: SKU, unit price in cents, quantity and category.
- `coupons` is a list of codes. Four kinds exist:
  - `PERCENT:n` takes n% off the cart.
  - `FIXED:amount:MIN:minimum` takes `amount` cents off if the cart is worth at least `minimum`
    cents at that point.
  - `CATEGORY:name:n` takes n% off the items in that category.
  - `BOGO:sku` makes every second unit of that SKU free (buy one, get one free).
- Item coupons (`BOGO`, `CATEGORY`) apply first, BOGO before CATEGORY. Cart coupons (`PERCENT`,
  `FIXED`) then apply to what is left, and only one cart coupon is used: the one that saves the
  customer the most.
- Every percentage discount is rounded down to a whole cent (the customer pays the extra
  fraction).
- The total never goes below zero.
- An unknown or malformed code is an error (raise or throw), so typos do not fail silently.

## A test list to start from

Write one test at a time, in roughly this order. Add tests as you discover cases; cross out the
ones that turn out not to matter.

1. An empty cart costs 0.
2. One item with quantity 1 costs its unit price.
3. Quantity multiplies the price.
4. Several items add up.
5. `PERCENT:10` on a 2000-cent cart gives 1800.
6. `PERCENT:15` on 999 cents: the discount is 149 cents (149.85 rounded down), so 850.
7. `FIXED:500:MIN:3000` on a 2999-cent cart gives 2999; on a 3000-cent cart, 2500.
8. `FIXED:5000:MIN:0` on a 3000-cent cart gives 0, not -2000.
9. With `PERCENT:10` and `FIXED:500:MIN:0`, only the bigger saving applies.
10. `CATEGORY:books:20` discounts only the books.
11. `BOGO:mug-1` on 3 mugs charges for 2.
12. `BOGO` then `CATEGORY` on the same item: the category discount applies to the price after BOGO.
13. `PERCENT` applies to the subtotal after item coupons.
14. `TENOFF` (unknown) and `PERCENT:abc` (malformed) are errors.

## Stretch

- Coupons can expire: add a date to the call and an expiry date to codes.
- `FIXED` coupons that only count items in one category toward the minimum.
- Report which coupons were used, for the receipt.

A reference solution with its tests is in `solution/python/`. Look at it only after your session:
there is no single right design, and your tests may be better.
