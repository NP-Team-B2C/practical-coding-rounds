import { Router } from "express";
import type { Store } from "../data/store.js";
import { markShipped } from "../services/orders.js";

/** Back-office endpoints used by the warehouse. (Authentication is handled by the gateway.) */
export function adminRoutes(store: Store): Router {
  const router = Router();
  router.get("/inventory", (_req, res) => {
    const rows = [...store.inventory.entries()]
      .map(([sku, available]) => ({ sku, name: store.products.get(sku)?.name ?? sku, available }))
      .sort((a, b) => a.sku.localeCompare(b.sku));
    res.json(rows);
  });
  router.post("/orders/:id/ship", (req, res) => {
    res.json(markShipped(store, req.params.id));
  });
  return router;
}
