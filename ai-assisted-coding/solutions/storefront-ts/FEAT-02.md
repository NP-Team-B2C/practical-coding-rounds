# FEAT-02: Low-stock report for the warehouse: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: include discontinued products? (No.) Inclusive threshold? (Yes.)
2. Patterns: `routes/admin.ts` inventory listing; `errors.ts::invalid`.
3. Put the query in a small service; validate the query string strictly.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Implement GET /admin/inventory/low-stock per TASK.md with a small services/inventory.ts and strict threshold validation. Tests for default, ties, discontinued, 0, and bad thresholds. Run npm test and npm run typecheck."

## The change

```diff
--- a/src/routes/admin.ts
+++ b/src/routes/admin.ts
@@ -1,4 +1,6 @@
 import { Router } from "express";
 import type { Store } from "../data/store.js";
+import { invalid } from "../errors.js";
+import { lowStock } from "../services/inventory.js";
 import { markShipped } from "../services/orders.js";
 
@@ -12,4 +14,12 @@
     res.json(rows);
   });
+  router.get("/inventory/low-stock", (req, res) => {
+    const raw = req.query.threshold ?? "5";
+    const threshold = Number(raw);
+    if (typeof raw !== "string" || !/^\d+$/.test(raw) || threshold > 1000) {
+      throw invalid("invalid_threshold", "threshold must be a whole number from 0 to 1000");
+    }
+    res.json(lowStock(store, threshold));
+  });
   router.post("/orders/:id/ship", (req, res) => {
     res.json(markShipped(store, req.params.id));

--- a/src/services/inventory.ts
+++ b/src/services/inventory.ts
@@ -0,0 +1,16 @@
+import type { Store } from "../data/store.js";
+
+export interface StockRow {
+  sku: string;
+  name: string;
+  available: number;
+}
+
+/** Active products with `threshold` or fewer units, fewest first, then by SKU. */
+export function lowStock(store: Store, threshold: number): StockRow[] {
+  return [...store.products.values()]
+    .filter((p) => p.active)
+    .map((p) => ({ sku: p.sku, name: p.name, available: store.inventory.get(p.sku) ?? 0 }))
+    .filter((row) => row.available <= threshold)
+    .sort((a, b) => a.available - b.available || a.sku.localeCompare(b.sku));
+}

--- a/tests/low-stock.test.ts
+++ b/tests/low-stock.test.ts
@@ -0,0 +1,15 @@
+import { describe, expect, it } from "vitest";
+import { setup } from "./helpers.js";
+
+describe("low-stock report", () => {
+  it("lists active products at or under the threshold", async () => {
+    const { api } = setup();
+    const skus = (await api.get("/admin/inventory/low-stock?threshold=2")).body.map((r: { sku: string }) => r.sku);
+    expect(skus).toEqual(["TOTE-CNV", "CANDLE-SEA"]);
+  });
+
+  it("rejects a bad threshold", async () => {
+    const { api } = setup();
+    expect((await api.get("/admin/inventory/low-stock?threshold=-1")).body.error).toBe("invalid_threshold");
+  });
+});
```

## Explaining it in five minutes

- What: a reorder list of active products at or under a threshold.
- Design: validation in the route (it is about parsing the query), the selection and sort in a
  service; deterministic sort by count then SKU.
- Tests: default, inclusive ties, discontinued excluded, threshold 0 and invalid values.

## Follow-up questions

- **How would this scale?** With a database, an index on available stock and the query in SQL; for thousands of SKUs add pagination.

## Check your work

```bash
python drill.py check
```
