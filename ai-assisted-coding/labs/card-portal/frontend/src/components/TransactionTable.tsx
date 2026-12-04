import type { Transaction } from "../api/types";
import { formatDate } from "../utils/dates";
import { formatCents } from "../utils/money";
import { StatusBadge } from "./StatusBadge";

interface Props {
  transactions: Transaction[];
  emptyMessage?: string;
}

export function TransactionTable({ transactions, emptyMessage = "No transactions yet." }: Props) {
  if (transactions.length === 0) {
    return <p className="empty">{emptyMessage}</p>;
  }
  return (
    <table className="table">
      <thead>
        <tr>
          <th>Date</th>
          <th>Merchant</th>
          <th>Category</th>
          <th className="num">Amount</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {transactions.map((t) => (
          <tr key={t.id} data-testid={`txn-${t.id}`}>
            <td>{formatDate(t.created_at)}</td>
            <td>
              {t.merchant}
              {t.kind === "refund" && <span className="tag">Refund</span>}
            </td>
            <td className="muted">{t.category}</td>
            <td className={t.amount_cents < 0 ? "num credit" : "num"}>{formatCents(t.amount_cents)}</td>
            <td>
              <StatusBadge status={t.status} />
              {t.decline_reason && <span className="muted small"> {t.decline_reason.replace(/_/g, " ")}</span>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
