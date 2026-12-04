import { describe, expect, it } from "vitest";
import { formatCents, parseDollarsToCents } from "../money";

describe("formatCents", () => {
  it("formats dollars with thousands separators", () => {
    expect(formatCents(123456)).toBe("$1,234.56");
    expect(formatCents(5)).toBe("$0.05");
    expect(formatCents(0)).toBe("$0.00");
  });
});

describe("parseDollarsToCents", () => {
  it("accepts common ways of typing an amount", () => {
    expect(parseDollarsToCents("12.34")).toBe(1234);
    expect(parseDollarsToCents("$1,200")).toBe(120000);
    expect(parseDollarsToCents("7.5")).toBe(750);
  });

  it("rejects bad input", () => {
    for (const bad of ["", "abc", "1.234", "-5", "0", "0.00"]) {
      expect(parseDollarsToCents(bad)).toBeNull();
    }
  });
});
