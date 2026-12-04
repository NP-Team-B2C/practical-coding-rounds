import { Router } from "express";
import type { Store } from "../data/store.js";
import { getProduct, listProducts } from "../services/catalog.js";

export function productRoutes(store: Store): Router {
  const router = Router();
  router.get("/", (req, res) => {
    const category = typeof req.query.category === "string" ? req.query.category : undefined;
    const q = typeof req.query.q === "string" ? req.query.q : undefined;
    res.json(listProducts(store, { category, q }));
  });
  router.get("/:sku", (req, res) => {
    res.json(getProduct(store, req.params.sku));
  });
  return router;
}
