import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { TransactionTable } from "../TransactionTable";
import { txn } from "./fixtures";

describe("TransactionTable", () => {
  it("shows merchant, formatted amount and status", () => {
    render(<TransactionTable transactions={[txn(), txn({ id: 2, merchant: "Shell", status: "pending", amount_cents: 6010 })]} />);
    expect(screen.getByText("Blue Bottle Coffee")).toBeTruthy();
    expect(screen.getByText("$42.50")).toBeTruthy();
    expect(screen.getByText("$60.10")).toBeTruthy();
    expect(screen.getByText("Pending")).toBeTruthy();
  });

  it("labels refunds", () => {
    render(<TransactionTable transactions={[txn({ id: 3, kind: "refund", amount_cents: -1000, original_txn_id: 1 })]} />);
    expect(screen.getByText("Refund")).toBeTruthy();
  });

  it("explains declines", () => {
    render(<TransactionTable transactions={[txn({ status: "declined", decline_reason: "insufficient_credit" })]} />);
    expect(screen.getByText(/insufficient credit/)).toBeTruthy();
  });

  it("shows a message when empty", () => {
    render(<TransactionTable transactions={[]} emptyMessage="Nothing here" />);
    expect(screen.getByText("Nothing here")).toBeTruthy();
  });
});
