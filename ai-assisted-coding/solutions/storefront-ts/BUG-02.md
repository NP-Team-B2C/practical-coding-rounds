# BUG-02: A $50.00 order was charged shipping: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`priceCart` in `src/services/pricing.ts` uses `subtotalCents > FREE_SHIPPING_THRESHOLD_CENTS`.
The rule is "$50.00 or more", so the comparison must be `>=`.

## How to find it quickly

1. Boundary report: exactly at the threshold. Look for the comparison, not the arithmetic.
2. `grep -n FREE_SHIPPING src` finds the only use.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Find where free shipping is decided and check the comparison against docs/RULES.md. Write a failing test for exactly $50.00 (2 mugs + 1 sock pack), fix it, and run the suite."

## The change

```diff
--- a/src/services/pricing.ts
+++ b/src/services/pricing.ts
@@ -21,5 +21,5 @@
   let shippingCents = 0;
   if (lines.length > 0) {
-    shippingCents = subtotalCents > FREE_SHIPPING_THRESHOLD_CENTS ? 0 : STANDARD_SHIPPING_CENTS;
+    shippingCents = subtotalCents >= FREE_SHIPPING_THRESHOLD_CENTS ? 0 : STANDARD_SHIPPING_CENTS;
   }
```

## A regression test

```ts
it("ships free at exactly $50.00", async () => {
  const { api } = setup();
  const id = await cartWith(api, [["MUG-12OZ", 2], ["SOCK-3PK", 1]]);
  expect((await api.get(`/carts/${id}`)).body.pricing.shippingCents).toBe(0);
});
```

## Explaining it in five minutes

- Symptom: exactly $50.00 paid shipping.
- Root cause: strict instead of inclusive comparison at the boundary.
- Fix: `>=`. Tests on both sides of the boundary.

## Follow-up questions

- **What other boundaries would you test?** $49.99 (if a price allowed it), an empty cart (no shipping), and that the threshold uses the subtotal before discounts.

## Traps

- Changing the constant to 4999 instead of the comparison.

## Check your work

```bash
python drill.py check
```
