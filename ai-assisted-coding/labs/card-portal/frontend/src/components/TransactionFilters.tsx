import type { TransactionStatus } from "../api/types";

interface Props {
  status: TransactionStatus | "";
  search: string;
  onStatusChange: (status: TransactionStatus | "") => void;
  onSearchChange: (search: string) => void;
}

export function TransactionFilters({ status, search, onStatusChange, onSearchChange }: Props) {
  return (
    <div className="filters">
      <label>
        Status
        <select value={status} onChange={(e) => onStatusChange(e.target.value as TransactionStatus | "")}>
          <option value="">All</option>
          <option value="pending">Pending</option>
          <option value="posted">Posted</option>
          <option value="declined">Declined</option>
        </select>
      </label>
      <label>
        Search
        <input
          type="search"
          placeholder="Merchant or category"
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
        />
      </label>
    </div>
  );
}
