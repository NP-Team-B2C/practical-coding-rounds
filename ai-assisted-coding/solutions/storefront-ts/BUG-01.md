# BUG-01: Coupons are discounting shipping: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`priceCart` in `src/services/pricing.ts` passes `subtotalCents + shippingCents` to
`discountFor` as the subtotal (with a comment that coupons apply "to what the customer pays"). For
percent coupons without a category, `discountFor` takes the percentage of that number, so shipping
gets discounted. Orders of $50+ ship free, so their shipping is 0 and they looked fine.

## How to find it quickly

1. Restate the rule (docs/RULES.md): coupons never discount shipping or tax.
2. Recompute the report: 10% of $24.00 = $2.40, but $3.00 = 10% of $29.99 = $24.00 + $5.99 shipping.
   The numbers name the bug before you open a file.
3. Path: `routes/carts.ts` -> `services/pricing.ts::priceCart` -> `services/promotions.ts::discountFor`.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read docs/RULES.md (Pricing) and src/services/pricing.ts and promotions.ts. A $24 tee with WELCOME10 got $3.00 off instead of $2.40. Explain which input produces $3.00. Don't edit yet."
2. "Write a failing Vitest test for that cart (discount 240, total 2759), run it, then fix priceCart so coupons see only the merchandise subtotal. Run npm test and npm run typecheck."

## The change

```diff
--- a/src/services/pricing.ts
+++ b/src/services/pricing.ts
@@ -25,6 +25,5 @@
 
   const promotion = findPromotion(store, cart.couponCode);
-  // coupons apply to what the customer pays for the order
-  const discountCents = promotion ? discountFor(store, promotion, lines, subtotalCents + shippingCents) : 0;
+  const discountCents = promotion ? discountFor(store, promotion, lines, subtotalCents) : 0;
 
   const taxableCents = subtotalCents - discountCents; // shipping is not taxed

--- a/tests/coupon-shipping.test.ts
+++ b/tests/coupon-shipping.test.ts
@@ -0,0 +1,10 @@
+import { describe, expect, it } from "vitest";
+import { cartWith, setup } from "./helpers.js";
+
+describe("coupons and shipping", () => {
+  it("does not discount shipping", async () => {
+    const { api } = setup();
+    const id = await cartWith(api, [["TEE-NAVY-M", 1]], { coupon: "WELCOME10" });
+    expect((await api.get(`/carts/${id}`)).body.pricing.discountCents).toBe(240);
+  });
+});
```

## A regression test

```ts
it("does not discount shipping", async () => {
  const { api } = setup();
  const id = await cartWith(api, [["TEE-NAVY-M", 1]], { coupon: "WELCOME10" });
  expect((await api.get(`/carts/${id}`)).body.pricing.discountCents).toBe(240);
});
```

## Explaining it in five minutes

- Symptom: small orders got slightly bigger coupon discounts.
- Root cause: the discount was computed on merchandise plus shipping; the rule says merchandise only.
  Big orders were unaffected because their shipping is free.
- Fix: pass the merchandise subtotal; remove the misleading comment.
- Evidence: the report as a test; tax follows the discounted merchandise; category and fixed
  coupons unchanged; suite and type check green.

## Follow-up questions

- **Why did the existing coupon test pass?** It used a $78 order: free shipping, so adding shipping added zero.
- **How much did it cost?** 10% of $5.99 per small-order coupon use, about 60 cents. Finance can size it from orders with a coupon and paid shipping.

## Traps

- Subtracting shipping inside discountFor instead of fixing the input.
- Changing the threshold logic: shipping is computed correctly.

## Check your work

```bash
python drill.py check
```
