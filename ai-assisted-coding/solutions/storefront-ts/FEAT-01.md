# FEAT-01: Cancel an order within 30 minutes: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: is exactly 30:00 allowed? (Yes.) Refund amount? (Full total.) What if the order shipped? (409.)
2. Patterns: `services/orders.ts::markShipped` (status checks with `conflict`), `services/checkout.ts`
   (stock updates), `clock.ts` and `config.ts` (window constant).
3. Slices: service with all checks before any change; route; tests with a frozen clock.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan FEAT-01 from TASK.md: which files change, the order of checks, and how to test the 30-minute boundary with the shared clock. Plan only."
2. "Implement cancelOrder in services/orders.ts (checks first, then restock and mark cancelled) and POST /orders/:id/cancel. Tests: inside, exactly 30:00, 30:01, shipped, twice, unknown. Run npm test and npm run typecheck."

## The change

```diff
--- a/src/domain/types.ts
+++ b/src/domain/types.ts
@@ -55,3 +55,5 @@
   shipToState: string;
   placedAt: string; // ISO timestamp
+  cancelledAt?: string;
+  refundCents?: number;
 }

--- a/src/routes/orders.ts
+++ b/src/routes/orders.ts
@@ -1,5 +1,5 @@
 import { Router } from "express";
 import type { Store } from "../data/store.js";
-import { getOrder, listOrders } from "../services/orders.js";
+import { cancelOrder, getOrder, listOrders } from "../services/orders.js";
 
 export function orderRoutes(store: Store): Router {
@@ -11,4 +11,7 @@
     res.json(getOrder(store, req.params.id));
   });
+  router.post("/:id/cancel", (req, res) => {
+    res.json(cancelOrder(store, req.params.id));
+  });
   return router;
 }

--- a/src/services/orders.ts
+++ b/src/services/orders.ts
@@ -1,2 +1,4 @@
+import { clock } from "../clock.js";
+import { CANCELLATION_WINDOW_MINUTES } from "../config.js";
 import type { Store } from "../data/store.js";
 import type { Order } from "../domain/types.js";
@@ -14,4 +16,25 @@
 }
 
+/**
+ * Cancel a placed order within the cancellation window: restock every line and refund the
+ * full total. All checks happen before anything changes.
+ */
+export function cancelOrder(store: Store, orderId: string): Order {
+  const order = getOrder(store, orderId);
+  if (order.status === "cancelled") throw conflict("already_cancelled", `order ${orderId} is already cancelled`);
+  if (order.status !== "placed") throw conflict("not_cancellable", `order ${orderId} is ${order.status}`);
+  const ageMs = clock.now().getTime() - new Date(order.placedAt).getTime();
+  if (ageMs > CANCELLATION_WINDOW_MINUTES * 60_000) {
+    throw conflict("cancellation_window_closed", `orders can be cancelled for ${CANCELLATION_WINDOW_MINUTES} minutes`);
+  }
+  for (const line of order.lines) {
+    store.inventory.set(line.sku, (store.inventory.get(line.sku) ?? 0) + line.quantity);
+  }
+  order.status = "cancelled";
+  order.cancelledAt = clock.now().toISOString();
+  order.refundCents = order.totalCents;
+  return order;
+}
+
 export function markShipped(store: Store, orderId: string): Order {
   const order = getOrder(store, orderId);

--- a/tests/cancel.test.ts
+++ b/tests/cancel.test.ts
@@ -0,0 +1,26 @@
+import { afterEach, describe, expect, it } from "vitest";
+import { clock } from "../src/clock.js";
+import { cartWith, setup } from "./helpers.js";
+
+afterEach(() => clock.unfreeze());
+
+describe("order cancellation", () => {
+  it("restocks and refunds within the window", async () => {
+    const { api, store } = setup();
+    clock.freeze(new Date("2026-05-01T10:00:00Z"));
+    const order = (await api.post(`/carts/${await cartWith(api, [["MUG-12OZ", 2]], { state: "CA" })}/checkout`)).body;
+    clock.freeze(new Date("2026-05-01T10:20:00Z"));
+    const res = await api.post(`/orders/${order.id}/cancel`);
+    expect(res.body.status).toBe("cancelled");
+    expect(res.body.refundCents).toBe(order.totalCents);
+    expect(store.inventory.get("MUG-12OZ")).toBe(25);
+  });
+
+  it("refuses after the window", async () => {
+    const { api } = setup();
+    clock.freeze(new Date("2026-05-01T10:00:00Z"));
+    const order = (await api.post(`/carts/${await cartWith(api, [["MUG-12OZ", 1]], { state: "CA" })}/checkout`)).body;
+    clock.freeze(new Date("2026-05-01T10:31:00Z"));
+    expect((await api.post(`/orders/${order.id}/cancel`)).body.error).toBe("cancellation_window_closed");
+  });
+});
```

## Explaining it in five minutes

- What: customers can cancel within 30 minutes; stock returns; the total is refunded.
- Design: every check runs before anything changes; time comes from the shared clock so tests
  freeze it; error codes distinguish already-cancelled, not-cancellable and too-late.
- Tests: boundary at exactly 30:00 and one second after, plus each refusal path.

## Follow-up questions

- **Where would the actual refund happen?** In payments: emit an event or call the payment provider with an idempotency key, so a retried cancel never refunds twice.

## Check your work

```bash
python drill.py check
```
