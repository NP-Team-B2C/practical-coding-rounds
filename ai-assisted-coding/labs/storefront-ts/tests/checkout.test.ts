import { describe, expect, it } from "vitest";
import { cartWith, setup } from "./helpers.js";

describe("checkout", () => {
  it("creates an order, reduces stock and removes the cart", async () => {
    const { api, store } = setup();
    const id = await cartWith(api, [["MUG-12OZ", 2], ["SOCK-3PK", 1]], { state: "TX" });
    const res = await api.post(`/carts/${id}/checkout`);
    expect(res.status).toBe(201);
    expect(res.body.status).toBe("placed");
    expect(res.body.totalCents).toBe(res.body.subtotalCents + res.body.shippingCents + res.body.taxCents);
    expect(store.inventory.get("MUG-12OZ")).toBe(23);
    expect(store.inventory.get("SOCK-3PK")).toBe(59);
    expect((await api.get(`/carts/${id}`)).status).toBe(404);
  });

  it("refuses an empty cart or a cart without a shipping state", async () => {
    const { api } = setup();
    expect((await api.post(`/carts/${await cartWith(api, [], { state: "CA" })}/checkout`)).body.error).toBe("empty_cart");
    expect((await api.post(`/carts/${await cartWith(api, [["MUG-12OZ", 1]])}/checkout`)).body.error).toBe("missing_ship_to");
  });

  it("refuses to oversell", async () => {
    const { api, store } = setup();
    const id = await cartWith(api, [["CANDLE-SEA", 3]], { state: "CA" });
    const res = await api.post(`/carts/${id}/checkout`);
    expect(res.status).toBe(409);
    expect(res.body.error).toBe("out_of_stock");
    expect(store.inventory.get("CANDLE-SEA")).toBe(2);
  });
});
