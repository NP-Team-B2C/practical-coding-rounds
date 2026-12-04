import { listPayments, schedulePayment } from "../api/client";
import { PaymentForm } from "../components/PaymentForm";
import { StatusBadge } from "../components/StatusBadge";
import { useAsync } from "../hooks/useAsync";
import { formatDate } from "../utils/dates";
import { formatCents } from "../utils/money";

export function PaymentsPage({ accountId }: { accountId: number }) {
  const payments = useAsync(() => listPayments(accountId), [accountId]);

  async function submit(amountCents: number, scheduledFor: string) {
    await schedulePayment(accountId, amountCents, scheduledFor);
    payments.reload();
  }

  return (
    <div>
      <h2>Payments</h2>
      <PaymentForm onSubmit={submit} />
      {payments.data && payments.data.length > 0 && (
        <table className="table">
          <thead>
            <tr>
              <th>Date</th>
              <th className="num">Amount</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {payments.data.map((p) => (
              <tr key={p.id}>
                <td>{formatDate(p.scheduled_for)}</td>
                <td className="num">{formatCents(p.amount_cents)}</td>
                <td>
                  <StatusBadge status={p.status} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
