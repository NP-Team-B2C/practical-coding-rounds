import { API_BASE } from "../config";
import type { Account, ApiErrorBody, Card, Payment, Statement, Summary, TransactionPage, TransactionStatus } from "./types";

export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    let body: Partial<ApiErrorBody> = {};
    try {
      body = await response.json();
    } catch {
      // not JSON (for example a proxy error page)
    }
    throw new ApiError(response.status, body.error ?? "http_error", body.message ?? response.statusText);
  }
  return (await response.json()) as T;
}

export interface TransactionQuery {
  status?: TransactionStatus | "";
  search?: string;
  page?: number;
  pageSize?: number;
}

/** Query string for GET /accounts/{id}/transactions. Empty filters are left out. */
export function buildTransactionsQuery(query: TransactionQuery): string {
  const params = new URLSearchParams();
  if (query.status) params.set("status", query.status);
  if (query.search) params.set("q", query.search.trim());
  if (query.page) params.set("page", String(query.page));
  if (query.pageSize) params.set("page_size", String(query.pageSize));
  return params.toString();
}

export const getAccount = (accountId: number) => request<Account>(`/accounts/${accountId}`);

export const getSummary = (accountId: number) => request<Summary>(`/accounts/${accountId}/summary`);

export function listTransactions(accountId: number, query: TransactionQuery = {}) {
  const qs = buildTransactionsQuery(query);
  return request<TransactionPage>(`/accounts/${accountId}/transactions${qs ? `?${qs}` : ""}`);
}

export const listCards = (accountId: number) => request<Card[]>(`/accounts/${accountId}/cards`);

export const freezeCard = (cardId: number) => request<Card>(`/cards/${cardId}/freeze`, { method: "POST" });

export const unfreezeCard = (cardId: number) => request<Card>(`/cards/${cardId}/unfreeze`, { method: "POST" });

export const listStatements = (accountId: number) => request<Statement[]>(`/accounts/${accountId}/statements`);

export const generateStatement = (accountId: number) =>
  request<Statement>(`/accounts/${accountId}/statements`, { method: "POST", body: JSON.stringify({}) });

export const listPayments = (accountId: number) => request<Payment[]>(`/accounts/${accountId}/payments`);

export const schedulePayment = (accountId: number, amountCents: number, scheduledFor?: string) =>
  request<Payment>(`/accounts/${accountId}/payments`, {
    method: "POST",
    body: JSON.stringify({ amount_cents: amountCents, scheduled_for: scheduledFor || undefined }),
  });
