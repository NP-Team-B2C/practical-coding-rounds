// Mirrors backend/app/schemas.py. Amounts are integer cents; dates are ISO strings (UTC).

export type TransactionStatus = "pending" | "posted" | "declined" | "reversed";
export type CardStatus = "active" | "frozen" | "closed";

export interface Account {
  id: number;
  customer_id: number;
  nickname: string;
  credit_limit_cents: number;
  apr_bps: number;
  statement_day: number;
  status: "active" | "closed";
  opened_at: string;
}

export interface Statement {
  id: number;
  account_id: number;
  period_start: string;
  period_end: string;
  opening_balance_cents: number;
  purchases_cents: number;
  credits_cents: number;
  payments_cents: number;
  interest_cents: number;
  fees_cents: number;
  closing_balance_cents: number;
  minimum_due_cents: number;
  due_date: string;
}

export interface Summary {
  account_id: number;
  credit_limit_cents: number;
  posted_balance_cents: number;
  pending_holds_cents: number;
  available_credit_cents: number;
  rewards_points: number;
  last_statement: Statement | null;
}

export interface Card {
  id: number;
  account_id: number;
  last4: string;
  kind: "physical" | "virtual";
  status: CardStatus;
  created_at: string;
}

export interface Transaction {
  id: number;
  account_id: number;
  card_id: number | null;
  kind: "purchase" | "refund";
  merchant: string;
  category: string;
  amount_cents: number;
  status: TransactionStatus;
  decline_reason: string | null;
  original_txn_id: number | null;
  created_at: string;
  posted_at: string | null;
}

export interface TransactionPage {
  items: Transaction[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface Payment {
  id: number;
  account_id: number;
  amount_cents: number;
  status: "scheduled" | "completed" | "failed" | "cancelled";
  source: string;
  scheduled_for: string;
  created_at: string;
  completed_at: string | null;
}

export interface ApiErrorBody {
  error: string;
  message: string;
}
