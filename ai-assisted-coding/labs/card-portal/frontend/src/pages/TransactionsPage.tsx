import { useState } from "react";
import { listTransactions } from "../api/client";
import type { TransactionStatus } from "../api/types";
import { Pagination } from "../components/Pagination";
import { TransactionFilters } from "../components/TransactionFilters";
import { TransactionTable } from "../components/TransactionTable";
import { useAsync } from "../hooks/useAsync";

const PAGE_SIZE = 20;

export function TransactionsPage({ accountId }: { accountId: number }) {
  const [status, setStatus] = useState<TransactionStatus | "">("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);

  const result = useAsync(
    () => listTransactions(accountId, { status, search, page, pageSize: PAGE_SIZE }),
    [accountId, status, search, page],
  );

  // Any filter change starts again from the first page.
  const changeStatus = (value: TransactionStatus | "") => {
    setStatus(value);
    setPage(1);
  };
  const changeSearch = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  return (
    <div>
      <h2>Transactions</h2>
      <TransactionFilters status={status} search={search} onStatusChange={changeStatus} onSearchChange={changeSearch} />
      {result.error && <p role="alert" className="error">{result.error}</p>}
      {result.loading && <p className="muted">Loading…</p>}
      {result.data && (
        <>
          <p className="muted small">{result.data.total} transactions</p>
          <TransactionTable transactions={result.data.items} emptyMessage="No transactions match these filters." />
          <Pagination page={result.data.page} totalPages={result.data.total_pages} onChange={setPage} />
        </>
      )}
    </div>
  );
}
