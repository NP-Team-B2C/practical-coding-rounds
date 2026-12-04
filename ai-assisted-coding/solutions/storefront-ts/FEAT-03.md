# FEAT-03: Buy X, get Y free promotions: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: the free unit is the same SKU at its price? (Yes.) Partial groups? (No discount.)
2. Patterns: the `Promotion` union in `domain/types.ts` and the `switch` in `discountFor`; TypeScript
   will point at every place that must handle the new type.
3. Slices: type + discount rule with tests; seed coupon; API tests through the cart.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Add a 'bogo' promotion type per TASK.md: extend the Promotion union, handle it in discountFor, and add SOCKS3FOR2 to the seed. Then run npm run typecheck to see if anything else needs to handle the new type."
2. "Add tests through the cart API for 1, 2, 3, 5 and 6 packs, a cart without socks, and tax on the discounted merchandise."

## The change

```diff
--- a/src/data/seed.ts
+++ b/src/data/seed.ts
@@ -23,4 +23,5 @@
   store.addPromotion({ code: "HOME20", type: "percent", percent: 20, category: "home" });
   store.addPromotion({ code: "SAVE15", type: "fixed", amountCents: 1500, minSubtotalCents: 7500 });
+  store.addPromotion({ code: "SOCKS3FOR2", type: "bogo", sku: "SOCK-3PK", buy: 2, get: 1 });
   return store;
 }

--- a/src/domain/types.ts
+++ b/src/domain/types.ts
@@ -21,5 +21,6 @@
 export type Promotion =
   | { code: string; type: "percent"; percent: number; category?: string; minSubtotalCents?: number }
-  | { code: string; type: "fixed"; amountCents: number; minSubtotalCents?: number };
+  | { code: string; type: "fixed"; amountCents: number; minSubtotalCents?: number }
+  | { code: string; type: "bogo"; sku: string; buy: number; get: number; minSubtotalCents?: number };
 
 export interface PricedLine {

--- a/src/services/promotions.ts
+++ b/src/services/promotions.ts
@@ -24,4 +24,11 @@
     case "fixed":
       return Math.min(promotion.amountCents, subtotalCents);
+    case "bogo": {
+      // every complete group of (buy + get) units of the SKU makes `get` units free
+      const line = lines.find((l) => l.sku === promotion.sku);
+      if (!line) return 0;
+      const groups = Math.floor(line.quantity / (promotion.buy + promotion.get));
+      return groups * promotion.get * line.unitPriceCents;
+    }
   }
 }

--- a/tests/bogo.test.ts
+++ b/tests/bogo.test.ts
@@ -0,0 +1,12 @@
+import { describe, expect, it } from "vitest";
+import { cartWith, setup } from "./helpers.js";
+
+describe("buy 2 get 1 socks", () => {
+  it("makes every third pack free", async () => {
+    const { api } = setup();
+    for (const [qty, off] of [[2, 0], [3, 1800], [5, 1800], [6, 3600]] as const) {
+      const id = await cartWith(api, [["SOCK-3PK", qty]], { coupon: "SOCKS3FOR2" });
+      expect((await api.get(`/carts/${id}`)).body.pricing.discountCents).toBe(off);
+    }
+  });
+});
```

## Explaining it in five minutes

- What: buy X get Y free coupons.
- Design: a new member of the Promotion union, so the compiler checks every switch; the discount is
  groups x get x unit price, so partial groups give nothing.
- Tests: the examples from the ticket, no socks, tax, and another buy/get combination.

## Follow-up questions

- **What if the free item should be the cheapest of a mixed set?** Then the promotion needs a list of SKUs and sorting units by price; the type and tests would change, so I would confirm the rule first.

## Check your work

```bash
python drill.py check
```
