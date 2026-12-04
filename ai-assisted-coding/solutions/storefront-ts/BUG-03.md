# BUG-03: Stock disappears after failed checkouts: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`checkout` in `src/services/checkout.ts` checks and decrements stock in one loop. When a
later line is out of stock it throws after earlier lines were already decremented, so a failed
checkout still removes stock. The function's own comment says checkout is all or nothing.

## How to find it quickly

1. Restate: all or nothing (docs/RULES.md and the docstring of `checkout`).
2. Reproduce the warehouse report: mugs, socks, then 3 candles (only 2 in stock); check the mug count.
3. Read the loop: what has already happened when the `throw` runs?

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Reproduce the warehouse report as a failing test: cart with 2 mugs, 1 sock pack and 3 candles (only 2 in stock), checkout should 409 and leave mug and sock stock unchanged."
2. "Fix checkout so it validates every line before changing any stock, keeping the existing behaviour for successful checkouts. Run npm test and npm run typecheck."

## The change

```diff
--- a/src/services/checkout.ts
+++ b/src/services/checkout.ts
@@ -15,5 +15,5 @@
   if (!cart.shipToState) throw invalid("missing_ship_to", "set a shipping state before checkout");
 
-  // check and reserve each line in one pass
+  // 1. check every line first
   for (const line of cart.lines) {
     const available = store.inventory.get(line.sku) ?? 0;
@@ -21,5 +21,8 @@
       throw conflict("out_of_stock", `${line.sku}: ${line.quantity} requested, ${available} available`);
     }
-    store.inventory.set(line.sku, available - line.quantity);
+  }
+  // 2. then reserve all of them
+  for (const line of cart.lines) {
+    store.inventory.set(line.sku, (store.inventory.get(line.sku) ?? 0) - line.quantity);
   }
```

## A regression test

```ts
it("changes no stock when a later line is out of stock", async () => {
  const { api, store } = setup();
  const id = await cartWith(api, [["MUG-12OZ", 2], ["CANDLE-SEA", 3]], { state: "CA" });
  expect((await api.post(`/carts/${id}/checkout`)).status).toBe(409);
  expect(store.inventory.get("MUG-12OZ")).toBe(25);
});
```

## Explaining it in five minutes

- Symptom: stock fell after failed checkouts.
- Root cause: check-and-decrement in one pass; a failure part-way left earlier decrements in place.
- Fix: two passes, validate everything, then decrement. With a real database this is a transaction
  (and row locks or a conditional UPDATE ... WHERE stock >= qty to handle concurrent buyers).
- Evidence: the warehouse scenario as a test; a successful checkout after fixing the cart reduces
  each line exactly once.

## Follow-up questions

- **Is two passes enough in production?** Not with concurrent checkouts: two carts can both pass validation. Use a transaction with a conditional update per line and roll back if any update affects zero rows.

## Traps

- Adding a try/catch that 'puts back' stock on failure: it works here but is fragile; validate first.

## Check your work

```bash
python drill.py check
```
