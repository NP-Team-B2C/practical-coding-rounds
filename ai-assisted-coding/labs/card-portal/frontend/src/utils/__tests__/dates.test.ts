import { describe, expect, it } from "vitest";
import { formatDate } from "../dates";

describe("formatDate", () => {
  it("treats backend datetimes as UTC", () => {
    expect(formatDate("2026-03-20T23:30:00")).toBe("Mar 20, 2026");
    expect(formatDate("2026-03-20")).toBe("Mar 20, 2026");
  });
});
