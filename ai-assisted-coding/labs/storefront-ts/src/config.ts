// Pricing policy. See docs/RULES.md for what each number means.
export const STANDARD_SHIPPING_CENTS = 599;
export const FREE_SHIPPING_THRESHOLD_CENTS = 5000; // merchandise subtotal, before discounts

// Sales tax by shipping state, in basis points (725 = 7.25%). Unknown states pay no tax here.
export const TAX_RATES_BPS: Record<string, number> = {
  CA: 725,
  NY: 800,
  TX: 625,
  WA: 650,
  OR: 0,
};

export const MAX_QUANTITY_PER_LINE = 20;
export const CANCELLATION_WINDOW_MINUTES = 30;
