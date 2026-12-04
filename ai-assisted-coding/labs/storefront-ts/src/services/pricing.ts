import { FREE_SHIPPING_THRESHOLD_CENTS, STANDARD_SHIPPING_CENTS, TAX_RATES_BPS } from "../config.js";
import type { Store } from "../data/store.js";
import type { Cart, PriceBreakdown, PricedLine } from "../domain/types.js";
import { applyBps } from "../utils/money.js";
import { discountFor, findPromotion } from "./promotions.js";

/** Price a cart. Order of operations is documented in docs/RULES.md ("Pricing"). */
export function priceCart(store: Store, cart: Cart): PriceBreakdown {
  const lines: PricedLine[] = cart.lines.map((line) => {
    const product = store.products.get(line.sku)!;
    return {
      sku: line.sku,
      name: product.name,
      quantity: line.quantity,
      unitPriceCents: product.priceCents,
      lineTotalCents: product.priceCents * line.quantity,
    };
  });
  const subtotalCents = lines.reduce((sum, l) => sum + l.lineTotalCents, 0);

  let shippingCents = 0;
  if (lines.length > 0) {
    shippingCents = subtotalCents >= FREE_SHIPPING_THRESHOLD_CENTS ? 0 : STANDARD_SHIPPING_CENTS;
  }

  const promotion = findPromotion(store, cart.couponCode);
  const discountCents = promotion ? discountFor(store, promotion, lines, subtotalCents) : 0;

  const taxableCents = subtotalCents - discountCents; // shipping is not taxed
  const rateBps = cart.shipToState ? TAX_RATES_BPS[cart.shipToState] ?? 0 : 0;
  const taxCents = applyBps(taxableCents, rateBps);

  return {
    lines,
    subtotalCents,
    discountCents,
    shippingCents,
    taxCents,
    totalCents: subtotalCents - discountCents + shippingCents + taxCents,
    couponCode: cart.couponCode,
  };
}
