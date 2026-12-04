import type { Store } from "../data/store.js";
import type { PricedLine, Promotion } from "../domain/types.js";
import { percentOf } from "../utils/money.js";

export function findPromotion(store: Store, code: string | null): Promotion | undefined {
  return code ? store.promotions.get(code.toUpperCase()) : undefined;
}

/**
 * Discount in cents for a promotion, given the priced lines and the merchandise subtotal.
 * Promotions never discount shipping or tax, and never take the merchandise below zero.
 */
export function discountFor(store: Store, promotion: Promotion, lines: PricedLine[], subtotalCents: number): number {
  if (promotion.minSubtotalCents && subtotalCents < promotion.minSubtotalCents) return 0;
  switch (promotion.type) {
    case "percent": {
      const base = promotion.category
        ? lines
            .filter((l) => store.products.get(l.sku)?.category === promotion.category)
            .reduce((sum, l) => sum + l.lineTotalCents, 0)
        : subtotalCents;
      return percentOf(base, promotion.percent);
    }
    case "fixed":
      return Math.min(promotion.amountCents, subtotalCents);
  }
}
