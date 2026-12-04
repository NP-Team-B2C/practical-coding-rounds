import { Store } from "./store.js";

/** Demo catalog used by `npm run dev` and by most tests. */
export function seededStore(): Store {
  const store = new Store();
  const add = (sku: string, name: string, category: string, priceCents: number, stock: number) =>
    store.addProduct({ sku, name, category, priceCents, active: true }, stock);

  add("TEE-NAVY-M", "Harbor Tee, navy, M", "apparel", 2400, 40);
  add("TEE-NAVY-L", "Harbor Tee, navy, L", "apparel", 2400, 3);
  add("HOOD-GRY-M", "Fog Hoodie, grey, M", "apparel", 5800, 12);
  add("SOCK-3PK", "Wool Socks, 3-pack", "apparel", 1800, 60);
  add("MUG-12OZ", "Lighthouse Mug, 12 oz", "home", 1600, 25);
  add("CANDLE-SEA", "Sea Salt Candle", "home", 2200, 2);
  add("TOTE-CNV", "Canvas Tote", "accessories", 1500, 0);
  add("CAP-LOGO", "Logo Cap", "accessories", 2000, 30);
  store.products.set("POSTER-OLD", {
    sku: "POSTER-OLD", name: "Vintage Poster", category: "home", priceCents: 3000, active: false,
  });
  store.inventory.set("POSTER-OLD", 5);

  store.addPromotion({ code: "WELCOME10", type: "percent", percent: 10 });
  store.addPromotion({ code: "HOME20", type: "percent", percent: 20, category: "home" });
  store.addPromotion({ code: "SAVE15", type: "fixed", amountCents: 1500, minSubtotalCents: 7500 });
  return store;
}
