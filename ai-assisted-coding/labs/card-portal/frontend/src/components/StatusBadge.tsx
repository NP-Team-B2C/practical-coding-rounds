const LABELS: Record<string, string> = {
  pending: "Pending",
  posted: "Posted",
  declined: "Declined",
  reversed: "Reversed",
  active: "Active",
  frozen: "Frozen",
  closed: "Closed",
  scheduled: "Scheduled",
  completed: "Completed",
  failed: "Failed",
  cancelled: "Cancelled",
};

export function StatusBadge({ status }: { status: string }) {
  return <span className={`badge badge-${status}`}>{LABELS[status] ?? status}</span>;
}
