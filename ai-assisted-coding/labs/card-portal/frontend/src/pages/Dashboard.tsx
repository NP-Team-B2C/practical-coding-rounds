import { getSummary, listTransactions } from "../api/client";
import { AccountSummary } from "../components/AccountSummary";
import { TransactionTable } from "../components/TransactionTable";
import { useAsync } from "../hooks/useAsync";

export function Dashboard({ accountId }: { accountId: number }) {
  const summary = useAsync(() => getSummary(accountId), [accountId]);
  const recent = useAsync(() => listTransactions(accountId, { pageSize: 5 }), [accountId]);

  return (
    <div>
      <h2>Overview</h2>
      {summary.error && <p role="alert" className="error">{summary.error}</p>}
      {summary.data && <AccountSummary summary={summary.data} />}
      <h2>Recent activity</h2>
      {recent.loading && <p className="muted">Loading…</p>}
      {recent.data && <TransactionTable transactions={recent.data.items} />}
    </div>
  );
}
