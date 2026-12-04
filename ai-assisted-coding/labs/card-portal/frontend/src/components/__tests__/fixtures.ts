import type { Transaction } from "../../api/types";

export function txn(overrides: Partial<Transaction> = {}): Transaction {
  return {
    id: 1,
    account_id: 1,
    card_id: 1,
    kind: "purchase",
    merchant: "Blue Bottle Coffee",
    category: "dining",
    amount_cents: 4250,
    status: "posted",
    decline_reason: null,
    original_txn_id: null,
    created_at: "2026-03-18T09:15:00",
    posted_at: "2026-03-19T02:00:00",
    ...overrides,
  };
}
