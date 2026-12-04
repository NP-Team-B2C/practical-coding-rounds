import { describe, expect, it } from "vitest";
import { setup } from "./helpers.js";

describe("catalog", () => {
  it("lists active products by name with stock", async () => {
    const { api } = setup();
    const res = await api.get("/products");
    expect(res.status).toBe(200);
    const names = res.body.map((p: { name: string }) => p.name);
    expect(names).toEqual([...names].sort((a: string, b: string) => a.localeCompare(b)));
    expect(names).not.toContain("Vintage Poster");
    expect(res.body.find((p: { sku: string }) => p.sku === "TOTE-CNV").available).toBe(0);
  });

  it("filters by category and searches by name or sku", async () => {
    const { api } = setup();
    const home = (await api.get("/products?category=home")).body.map((p: { sku: string }) => p.sku);
    expect(home.sort()).toEqual(["CANDLE-SEA", "MUG-12OZ"]);
    const search = (await api.get("/products?q=hood")).body.map((p: { sku: string }) => p.sku);
    expect(search).toEqual(["HOOD-GRY-M"]);
  });

  it("returns 404 for an unknown sku", async () => {
    const { api } = setup();
    const res = await api.get("/products/NOPE");
    expect(res.status).toBe(404);
    expect(res.body.error).toBe("not_found");
  });
});
