import { afterEach, describe, expect, it } from "vitest";
import { clock } from "../src/clock.js";
import { cartWith, setup } from "./helpers.js";

afterEach(() => clock.unfreeze());

describe("orders", () => {
  it("lists orders newest first and fetches one", async () => {
    const { api } = setup();
    clock.freeze(new Date("2026-05-01T10:00:00Z"));
    const first = (await api.post(`/carts/${await cartWith(api, [["MUG-12OZ", 1]], { state: "CA" })}/checkout`)).body;
    clock.freeze(new Date("2026-05-01T11:00:00Z"));
    const second = (await api.post(`/carts/${await cartWith(api, [["CAP-LOGO", 1]], { state: "CA" })}/checkout`)).body;
    const ids = (await api.get("/orders")).body.map((o: { id: string }) => o.id);
    expect(ids).toEqual([second.id, first.id]);
    expect((await api.get(`/orders/${first.id}`)).body.placedAt).toBe("2026-05-01T10:00:00.000Z");
    expect((await api.get("/orders/o-9999")).status).toBe(404);
  });

  it("ships an order once", async () => {
    const { api } = setup();
    const order = (await api.post(`/carts/${await cartWith(api, [["MUG-12OZ", 1]], { state: "CA" })}/checkout`)).body;
    expect((await api.post(`/admin/orders/${order.id}/ship`)).body.status).toBe("shipped");
    expect((await api.post(`/admin/orders/${order.id}/ship`)).body.error).toBe("not_shippable");
  });
});
