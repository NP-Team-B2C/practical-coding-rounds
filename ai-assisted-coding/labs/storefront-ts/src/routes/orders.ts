import { Router } from "express";
import type { Store } from "../data/store.js";
import { getOrder, listOrders } from "../services/orders.js";

export function orderRoutes(store: Store): Router {
  const router = Router();
  router.get("/", (_req, res) => {
    res.json(listOrders(store));
  });
  router.get("/:id", (req, res) => {
    res.json(getOrder(store, req.params.id));
  });
  return router;
}
