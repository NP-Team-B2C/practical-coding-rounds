import request from "supertest";
import { createApp } from "../src/app.js";
import { seededStore } from "../src/data/seed.js";

/** A fresh app and store for each test. */
export function setup() {
  const store = seededStore();
  const app = createApp(store);
  const api = request(app);
  return { store, app, api };
}

/** Create a cart, add lines, optionally set ship-to and coupon. Returns the cart id. */
export async function cartWith(
  api: ReturnType<typeof request>,
  lines: Array<[sku: string, quantity: number]>,
  opts: { state?: string; coupon?: string } = {},
): Promise<string> {
  const id = (await api.post("/carts")).body.cart.id as string;
  for (const [sku, quantity] of lines) {
    const res = await api.post(`/carts/${id}/items`).send({ sku, quantity });
    if (res.status !== 200) throw new Error(`add ${sku}: ${res.status} ${JSON.stringify(res.body)}`);
  }
  if (opts.state) await api.put(`/carts/${id}/ship-to`).send({ state: opts.state });
  if (opts.coupon) await api.put(`/carts/${id}/coupon`).send({ code: opts.coupon });
  return id;
}
