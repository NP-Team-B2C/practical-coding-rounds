import type { Statement } from "../api/types";
import { formatDate } from "../utils/dates";
import { formatCents } from "../utils/money";

export function StatementList({ statements }: { statements: Statement[] }) {
  if (statements.length === 0) return <p className="empty">No statements yet.</p>;
  return (
    <table className="table">
      <thead>
        <tr>
          <th>Period</th>
          <th className="num">Purchases</th>
          <th className="num">Credits</th>
          <th className="num">Payments</th>
          <th className="num">Interest</th>
          <th className="num">Balance</th>
          <th className="num">Minimum due</th>
          <th>Due</th>
        </tr>
      </thead>
      <tbody>
        {statements.map((s) => (
          <tr key={s.id}>
            <td>
              {formatDate(s.period_start)} – {formatDate(s.period_end)}
            </td>
            <td className="num">{formatCents(s.purchases_cents)}</td>
            <td className="num">{formatCents(s.credits_cents)}</td>
            <td className="num">{formatCents(s.payments_cents)}</td>
            <td className="num">{formatCents(s.interest_cents)}</td>
            <td className="num">{formatCents(s.closing_balance_cents)}</td>
            <td className="num">{formatCents(s.minimum_due_cents)}</td>
            <td>{formatDate(s.due_date)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
