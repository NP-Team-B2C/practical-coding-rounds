import type { Store } from "../data/store.js";
import type { Order } from "../domain/types.js";
import { conflict, notFound } from "../errors.js";

export function getOrder(store: Store, orderId: string): Order {
  const order = store.orders.get(orderId);
  if (!order) throw notFound(`order ${orderId}`);
  return order;
}

/** Newest first. */
export function listOrders(store: Store): Order[] {
  return [...store.orders.values()].sort((a, b) => b.placedAt.localeCompare(a.placedAt) || b.id.localeCompare(a.id));
}

export function markShipped(store: Store, orderId: string): Order {
  const order = getOrder(store, orderId);
  if (order.status !== "placed") throw conflict("not_shippable", `order ${orderId} is ${order.status}`);
  order.status = "shipped";
  return order;
}
