import type { Cart, Order, Product, Promotion } from "../domain/types.js";

/**
 * In-memory data store. A real deployment uses Postgres; the interface is the same.
 * Every test creates its own Store, so tests never share state.
 */
export class Store {
  products = new Map<string, Product>();
  inventory = new Map<string, number>(); // sku -> units available
  carts = new Map<string, Cart>();
  orders = new Map<string, Order>();
  promotions = new Map<string, Promotion>(); // by upper-case code
  private counters = { cart: 0, order: 0 };

  nextId(kind: "cart" | "order"): string {
    this.counters[kind] += 1;
    return `${kind === "cart" ? "c" : "o"}-${String(this.counters[kind]).padStart(4, "0")}`;
  }

  addProduct(product: Product, stock: number): void {
    this.products.set(product.sku, product);
    this.inventory.set(product.sku, stock);
  }

  addPromotion(promotion: Promotion): void {
    this.promotions.set(promotion.code.toUpperCase(), promotion);
  }
}
