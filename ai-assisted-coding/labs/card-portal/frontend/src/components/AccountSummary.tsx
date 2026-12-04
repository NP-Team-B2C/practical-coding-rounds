import type { Summary } from "../api/types";
import { formatDate } from "../utils/dates";
import { formatCents } from "../utils/money";

export function AccountSummary({ summary }: { summary: Summary }) {
  const statement = summary.last_statement;
  return (
    <section className="tiles">
      <div className="tile">
        <h3>Current balance</h3>
        <p className="big">{formatCents(summary.posted_balance_cents)}</p>
        <p className="muted small">Pending: {formatCents(summary.pending_holds_cents)}</p>
      </div>
      <div className="tile">
        <h3>Available credit</h3>
        <p className="big">{formatCents(summary.available_credit_cents)}</p>
        <p className="muted small">Limit: {formatCents(summary.credit_limit_cents)}</p>
      </div>
      <div className="tile">
        <h3>Rewards</h3>
        <p className="big">{summary.rewards_points.toLocaleString("en-US")} pts</p>
      </div>
      <div className="tile">
        <h3>Statement</h3>
        {statement ? (
          <>
            <p className="big">{formatCents(statement.closing_balance_cents)}</p>
            <p className="muted small">
              Minimum {formatCents(statement.minimum_due_cents)} due {formatDate(statement.due_date)}
            </p>
          </>
        ) : (
          <p className="muted">No statement yet</p>
        )}
      </div>
    </section>
  );
}
