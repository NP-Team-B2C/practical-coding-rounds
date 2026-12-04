import { Router } from "express";
import type { Store } from "../data/store.js";
import type { Cart } from "../domain/types.js";
import { addItem, applyCoupon, createCart, getCart, setQuantity, setShipTo } from "../services/cart.js";
import { checkout } from "../services/checkout.js";
import { priceCart } from "../services/pricing.js";

export function cartRoutes(store: Store): Router {
  const router = Router();
  const withPricing = (cart: Cart) => ({ cart, pricing: priceCart(store, cart) });

  router.post("/", (_req, res) => {
    res.status(201).json(withPricing(createCart(store)));
  });
  router.get("/:id", (req, res) => {
    res.json(withPricing(getCart(store, req.params.id)));
  });
  router.post("/:id/items", (req, res) => {
    const { sku, quantity } = req.body ?? {};
    res.json(withPricing(addItem(store, req.params.id, String(sku), quantity)));
  });
  router.put("/:id/items/:sku", (req, res) => {
    res.json(withPricing(setQuantity(store, req.params.id, req.params.sku, req.body?.quantity)));
  });
  router.put("/:id/coupon", (req, res) => {
    res.json(withPricing(applyCoupon(store, req.params.id, req.body?.code ?? null)));
  });
  router.put("/:id/ship-to", (req, res) => {
    res.json(withPricing(setShipTo(store, req.params.id, req.body?.state)));
  });
  router.post("/:id/checkout", (req, res) => {
    res.status(201).json(checkout(store, req.params.id));
  });
  return router;
}
