import type { Store } from "../data/store.js";
import type { Product } from "../domain/types.js";
import { notFound } from "../errors.js";

export interface ProductView extends Product {
  available: number;
}

const view = (store: Store, p: Product): ProductView => ({ ...p, available: store.inventory.get(p.sku) ?? 0 });

/** Active products, sorted by name. `q` matches name or SKU, case-insensitively. */
export function listProducts(store: Store, opts: { category?: string; q?: string } = {}): ProductView[] {
  const q = opts.q?.trim().toLowerCase();
  return [...store.products.values()]
    .filter((p) => p.active)
    .filter((p) => !opts.category || p.category === opts.category)
    .filter((p) => !q || p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q))
    .sort((a, b) => a.name.localeCompare(b.name))
    .map((p) => view(store, p));
}

export function getProduct(store: Store, sku: string): ProductView {
  const product = store.products.get(sku);
  if (!product) throw notFound(`product ${sku}`);
  return view(store, product);
}
