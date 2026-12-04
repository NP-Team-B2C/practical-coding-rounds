export interface Product {
  sku: string;
  name: string;
  category: string;
  priceCents: number;
  active: boolean;
}

export interface CartLine {
  sku: string;
  quantity: number;
}

export interface Cart {
  id: string;
  lines: CartLine[];
  couponCode: string | null;
  shipToState: string | null;
}

export type Promotion =
  | { code: string; type: "percent"; percent: number; category?: string; minSubtotalCents?: number }
  | { code: string; type: "fixed"; amountCents: number; minSubtotalCents?: number };

export interface PricedLine {
  sku: string;
  name: string;
  quantity: number;
  unitPriceCents: number;
  lineTotalCents: number;
}

export interface PriceBreakdown {
  lines: PricedLine[];
  subtotalCents: number;
  discountCents: number;
  shippingCents: number;
  taxCents: number;
  totalCents: number;
  couponCode: string | null;
}

export type OrderStatus = "placed" | "shipped" | "cancelled";

export interface Order {
  id: string;
  cartId: string;
  status: OrderStatus;
  lines: PricedLine[];
  subtotalCents: number;
  discountCents: number;
  shippingCents: number;
  taxCents: number;
  totalCents: number;
  shipToState: string;
  placedAt: string; // ISO timestamp
}
