import { useState, type FormEvent } from "react";
import { parseDollarsToCents } from "../utils/money";

interface Props {
  onSubmit: (amountCents: number, scheduledFor: string) => Promise<void>;
}

export function PaymentForm({ onSubmit }: Props) {
  const [amount, setAmount] = useState("");
  const [date, setDate] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const cents = parseDollarsToCents(amount);
    if (cents === null) {
      setError("Enter an amount like 125.00");
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await onSubmit(cents, date);
      setAmount("");
      setDate("");
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="payment-form" onSubmit={handleSubmit}>
      <label>
        Amount
        <input value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="0.00" inputMode="decimal" />
      </label>
      <label>
        Pay on (optional)
        <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
      </label>
      <button type="submit" disabled={busy}>
        {busy ? "Scheduling…" : "Schedule payment"}
      </button>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
    </form>
  );
}
