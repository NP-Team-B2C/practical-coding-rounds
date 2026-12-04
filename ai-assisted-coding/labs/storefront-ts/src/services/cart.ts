import { MAX_QUANTITY_PER_LINE } from "../config.js";
import type { Store } from "../data/store.js";
import type { Cart } from "../domain/types.js";
import { invalid, notFound } from "../errors.js";

export function createCart(store: Store): Cart {
  const cart: Cart = { id: store.nextId("cart"), lines: [], couponCode: null, shipToState: null };
  store.carts.set(cart.id, cart);
  return cart;
}

export function getCart(store: Store, cartId: string): Cart {
  const cart = store.carts.get(cartId);
  if (!cart) throw notFound(`cart ${cartId}`);
  return cart;
}

function checkQuantity(quantity: unknown, allowZero: boolean): number {
  const min = allowZero ? 0 : 1;
  if (typeof quantity !== "number" || !Number.isInteger(quantity) || quantity < min) {
    throw invalid("invalid_quantity", `quantity must be a whole number of at least ${min}`);
  }
  if (quantity > MAX_QUANTITY_PER_LINE) {
    throw invalid("quantity_too_large", `at most ${MAX_QUANTITY_PER_LINE} of one item per order`);
  }
  return quantity;
}

function sellable(store: Store, sku: string): void {
  const product = store.products.get(sku);
  if (!product) throw notFound(`product ${sku}`);
  if (!product.active) throw invalid("product_unavailable", `${sku} is no longer sold`);
}

/** Add units of a product. Adding a SKU that is already in the cart increases its quantity. */
export function addItem(store: Store, cartId: string, sku: string, quantity: unknown): Cart {
  const cart = getCart(store, cartId);
  const qty = checkQuantity(quantity, false);
  sellable(store, sku);
  const line = cart.lines.find((l) => l.sku === sku);
  if (line) {
    line.quantity = checkQuantity(line.quantity + qty, false);
  } else {
    cart.lines.push({ sku, quantity: qty });
  }
  return cart;
}

/** Set the quantity of a line that is already in the cart. 0 removes the line. */
export function setQuantity(store: Store, cartId: string, sku: string, quantity: unknown): Cart {
  const cart = getCart(store, cartId);
  const qty = checkQuantity(quantity, true);
  const index = cart.lines.findIndex((l) => l.sku === sku);
  if (index === -1) throw notFound(`${sku} in cart ${cartId}`);
  if (qty === 0) {
    cart.lines.splice(index, 1);
  } else {
    cart.lines[index].quantity = qty;
  }
  return cart;
}

export function applyCoupon(store: Store, cartId: string, code: unknown): Cart {
  const cart = getCart(store, cartId);
  if (code === null || code === "") {
    cart.couponCode = null;
    return cart;
  }
  if (typeof code !== "string" || !store.promotions.has(code.trim().toUpperCase())) {
    throw invalid("unknown_coupon", "that coupon code is not valid");
  }
  cart.couponCode = code.trim().toUpperCase();
  return cart;
}

export function setShipTo(store: Store, cartId: string, state: unknown): Cart {
  const cart = getCart(store, cartId);
  if (typeof state !== "string" || !/^[A-Za-z]{2}$/.test(state.trim())) {
    throw invalid("invalid_state", "state must be a two-letter code such as CA");
  }
  cart.shipToState = state.trim().toUpperCase();
  return cart;
}
