import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, buildTransactionsQuery, getSummary } from "../client";

function mockFetch(status: number, body: unknown) {
  const fn = vi.fn().mockResolvedValue({
    ok: status >= 200 && status < 300,
    status,
    statusText: "status " + status,
    json: async () => body,
  });
  vi.stubGlobal("fetch", fn);
  return fn;
}

afterEach(() => vi.unstubAllGlobals());

describe("api client", () => {
  it("calls the backend through /api", async () => {
    const fetchMock = mockFetch(200, { account_id: 1 });
    await getSummary(1);
    expect(fetchMock.mock.calls[0][0]).toBe("/api/accounts/1/summary");
  });

  it("turns error bodies into ApiError", async () => {
    mockFetch(404, { error: "not_found", message: "account 9 not found" });
    await expect(getSummary(9)).rejects.toMatchObject({ status: 404, code: "not_found" });
    await expect(getSummary(9)).rejects.toBeInstanceOf(ApiError);
  });

  it("builds the transactions query string, leaving out empty filters", () => {
    expect(buildTransactionsQuery({ search: " coffee ", page: 2, pageSize: 20 })).toBe("q=coffee&page=2&page_size=20");
    expect(buildTransactionsQuery({})).toBe("");
  });
});
