import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { PaymentForm } from "../PaymentForm";

describe("PaymentForm", () => {
  it("rejects an invalid amount without calling the API", () => {
    const onSubmit = vi.fn();
    render(<PaymentForm onSubmit={onSubmit} />);
    fireEvent.change(screen.getByPlaceholderText("0.00"), { target: { value: "12.345" } });
    fireEvent.click(screen.getByRole("button", { name: "Schedule payment" }));
    expect(screen.getByRole("alert").textContent).toContain("Enter an amount");
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("submits the amount in cents", async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    render(<PaymentForm onSubmit={onSubmit} />);
    fireEvent.change(screen.getByPlaceholderText("0.00"), { target: { value: "12.50" } });
    fireEvent.click(screen.getByRole("button", { name: "Schedule payment" }));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(1250, ""));
  });
});
