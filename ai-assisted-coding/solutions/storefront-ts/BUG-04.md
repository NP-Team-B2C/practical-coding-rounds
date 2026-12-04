# BUG-04: Changing a quantity in the cart adds to it: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`setQuantity` in `src/services/cart.ts` does `cart.lines[index].quantity += qty` instead of
assigning it. Quantity 0 takes a different branch (remove), so removal worked and hid the bug.

## How to find it quickly

1. The report gives exact numbers: 2 -> "3" shows 5, then "1" shows 6. That is addition.
2. Path: `routes/carts.ts` PUT handler -> `services/cart.ts::setQuantity`.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Trace PUT /carts/:id/items/:sku to the service and explain how 2 then 3 becomes 5. Then write a failing test, fix it, and run the suite."

## The change

```diff
--- a/src/services/cart.ts
+++ b/src/services/cart.ts
@@ -56,5 +56,5 @@
     cart.lines.splice(index, 1);
   } else {
-    cart.lines[index].quantity += qty;
+    cart.lines[index].quantity = qty;
   }
   return cart;
```

## A regression test

```ts
it("sets, not adds", async () => {
  const { api } = setup();
  const id = (await api.post("/carts")).body.cart.id;
  await api.post(`/carts/${id}/items`).send({ sku: "MUG-12OZ", quantity: 2 });
  const res = await api.put(`/carts/${id}/items/MUG-12OZ`).send({ quantity: 3 });
  expect(res.body.cart.lines[0].quantity).toBe(3);
});
```

## Explaining it in five minutes

- Symptom: changing a quantity added to it.
- Root cause: `+=` instead of `=` in setQuantity; the 0 branch worked, so the existing test passed.
- Fix: assign. Tests for set up, set down, add still adds, 0 removes.

## Follow-up questions

- **What else could break with +=?** It bypassed the 20-unit cap: repeated updates could exceed it. Assigning after validation restores the cap.

## Traps

- Changing the route to call addItem with a computed difference.

## Check your work

```bash
python drill.py check
```
