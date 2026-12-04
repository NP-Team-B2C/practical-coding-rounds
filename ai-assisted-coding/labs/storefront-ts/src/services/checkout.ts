import { clock } from "../clock.js";
import type { Store } from "../data/store.js";
import type { Order } from "../domain/types.js";
import { conflict, invalid } from "../errors.js";
import { getCart } from "./cart.js";
import { priceCart } from "./pricing.js";

/**
 * Turn a cart into an order. Either the whole order succeeds and every line's stock is reduced,
 * or nothing changes (docs/RULES.md, "Inventory").
 */
export function checkout(store: Store, cartId: string): Order {
  const cart = getCart(store, cartId);
  if (cart.lines.length === 0) throw invalid("empty_cart", "the cart is empty");
  if (!cart.shipToState) throw invalid("missing_ship_to", "set a shipping state before checkout");

  // 1. check every line first
  for (const line of cart.lines) {
    const available = store.inventory.get(line.sku) ?? 0;
    if (line.quantity > available) {
      throw conflict("out_of_stock", `${line.sku}: ${line.quantity} requested, ${available} available`);
    }
  }
  // 2. then reserve all of them
  for (const line of cart.lines) {
    store.inventory.set(line.sku, (store.inventory.get(line.sku) ?? 0) - line.quantity);
  }

  const pricing = priceCart(store, cart);
  const order: Order = {
    id: store.nextId("order"),
    cartId: cart.id,
    status: "placed",
    lines: pricing.lines,
    subtotalCents: pricing.subtotalCents,
    discountCents: pricing.discountCents,
    shippingCents: pricing.shippingCents,
    taxCents: pricing.taxCents,
    totalCents: pricing.totalCents,
    shipToState: cart.shipToState,
    placedAt: clock.now().toISOString(),
  };
  store.orders.set(order.id, order);
  store.carts.delete(cart.id);
  return order;
}
