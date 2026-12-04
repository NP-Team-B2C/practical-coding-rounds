import { describe, expect, it } from "vitest";
import { setup } from "./helpers.js";

describe("cart", () => {
  it("adds items and increases the quantity for a repeated sku", async () => {
    const { api } = setup();
    const id = (await api.post("/carts")).body.cart.id;
    await api.post(`/carts/${id}/items`).send({ sku: "MUG-12OZ", quantity: 1 });
    const res = await api.post(`/carts/${id}/items`).send({ sku: "MUG-12OZ", quantity: 2 });
    expect(res.body.cart.lines).toEqual([{ sku: "MUG-12OZ", quantity: 3 }]);
    expect(res.body.pricing.subtotalCents).toBe(4800);
  });

  it("validates quantities", async () => {
    const { api } = setup();
    const id = (await api.post("/carts")).body.cart.id;
    for (const [quantity, code] of [[0, "invalid_quantity"], [1.5, "invalid_quantity"], [21, "quantity_too_large"]] as const) {
      const res = await api.post(`/carts/${id}/items`).send({ sku: "MUG-12OZ", quantity });
      expect(res.status).toBe(422);
      expect(res.body.error).toBe(code);
    }
  });

  it("rejects unknown and discontinued products", async () => {
    const { api } = setup();
    const id = (await api.post("/carts")).body.cart.id;
    expect((await api.post(`/carts/${id}/items`).send({ sku: "NOPE", quantity: 1 })).status).toBe(404);
    expect((await api.post(`/carts/${id}/items`).send({ sku: "POSTER-OLD", quantity: 1 })).body.error).toBe("product_unavailable");
  });

  it("setting a quantity to 0 removes the line", async () => {
    const { api } = setup();
    const id = (await api.post("/carts")).body.cart.id;
    await api.post(`/carts/${id}/items`).send({ sku: "MUG-12OZ", quantity: 2 });
    const res = await api.put(`/carts/${id}/items/MUG-12OZ`).send({ quantity: 0 });
    expect(res.body.cart.lines).toEqual([]);
    expect((await api.put(`/carts/${id}/items/MUG-12OZ`).send({ quantity: 1 })).status).toBe(404);
  });

  it("normalizes ship-to and coupon codes", async () => {
    const { api } = setup();
    const id = (await api.post("/carts")).body.cart.id;
    expect((await api.put(`/carts/${id}/ship-to`).send({ state: " ca " })).body.cart.shipToState).toBe("CA");
    expect((await api.put(`/carts/${id}/coupon`).send({ code: "welcome10" })).body.cart.couponCode).toBe("WELCOME10");
    expect((await api.put(`/carts/${id}/coupon`).send({ code: "BOGUS" })).body.error).toBe("unknown_coupon");
    expect((await api.put(`/carts/${id}/coupon`).send({ code: null })).body.cart.couponCode).toBeNull();
  });
});
