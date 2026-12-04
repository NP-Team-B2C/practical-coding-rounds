import { describe, expect, it } from "vitest";
import { cartWith, setup } from "./helpers.js";

const pricing = async (api: ReturnType<typeof setup>["api"], id: string) => (await api.get(`/carts/${id}`)).body.pricing;

describe("pricing", () => {
  it("charges standard shipping under the free-shipping threshold", async () => {
    const { api } = setup();
    const p = await pricing(api, await cartWith(api, [["TEE-NAVY-M", 1]]));
    expect([p.subtotalCents, p.shippingCents, p.totalCents]).toEqual([2400, 599, 2999]);
  });

  it("ships free well above the threshold", async () => {
    const { api } = setup();
    const p = await pricing(api, await cartWith(api, [["HOOD-GRY-M", 1], ["MUG-12OZ", 1]]));
    expect([p.subtotalCents, p.shippingCents]).toEqual([7400, 0]);
  });

  it("an empty cart costs nothing", async () => {
    const { api } = setup();
    const p = await pricing(api, await cartWith(api, []));
    expect(p.totalCents).toBe(0);
  });

  it("applies a percent coupon to merchandise", async () => {
    const { api } = setup();
    const p = await pricing(api, await cartWith(api, [["HOOD-GRY-M", 1], ["CAP-LOGO", 1]], { coupon: "WELCOME10" }));
    expect([p.subtotalCents, p.discountCents, p.shippingCents, p.totalCents]).toEqual([7800, 780, 0, 7020]);
  });

  it("limits a category coupon to that category", async () => {
    const { api } = setup();
    const p = await pricing(api, await cartWith(api, [["MUG-12OZ", 2], ["HOOD-GRY-M", 1]], { coupon: "HOME20" }));
    expect(p.discountCents).toBe(640); // 20% of the two mugs only
  });

  it("requires the minimum subtotal for a fixed coupon", async () => {
    const { api } = setup();
    const small = await pricing(api, await cartWith(api, [["HOOD-GRY-M", 1]], { coupon: "SAVE15" }));
    const big = await pricing(api, await cartWith(api, [["HOOD-GRY-M", 1], ["CAP-LOGO", 1]], { coupon: "SAVE15" }));
    expect(small.discountCents).toBe(0);
    expect(big.discountCents).toBe(1500);
  });

  it("taxes discounted merchandise by state but not shipping", async () => {
    const { api } = setup();
    const ca = await pricing(api, await cartWith(api, [["TEE-NAVY-M", 1]], { state: "CA" }));
    expect([ca.taxCents, ca.totalCents]).toEqual([174, 3173]); // 7.25% of 24.00
    const or = await pricing(api, await cartWith(api, [["TEE-NAVY-M", 1]], { state: "OR" }));
    expect(or.taxCents).toBe(0);
    const ny = await pricing(api, await cartWith(api, [["HOOD-GRY-M", 1], ["CAP-LOGO", 1]], { state: "NY", coupon: "WELCOME10" }));
    expect(ny.taxCents).toBe(562); // 8% of (78.00 - 7.80)
  });
});
