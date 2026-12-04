# Architecture

```
Browser (React)                       FastAPI                                  SQLite
pages/ -> components/                 api/<area>.py  ->  services/<area>.py  ->  repositories/<area>.py
   |                                     ^                      |
   +-> api/client.ts --- /api/... ------+      schemas.py       +-> models.py
                    (Vite proxy strips /api)  (JSON contract)
Card network ---------------------------> POST /authorizations, POST /transactions/{id}/post
```

## A request, end to end: "show my pending transactions"

1. `pages/TransactionsPage.tsx` keeps `status` in state and calls `listTransactions(accountId, {status, ...})`.
2. `api/client.ts` builds the query string with `buildTransactionsQuery` and calls
   `GET /api/accounts/{id}/transactions?status=pending&page=1&page_size=20`.
3. Vite forwards it to `GET /accounts/{id}/transactions` on the backend.
4. `app/api/accounts.py::list_transactions` validates the query parameters and calls
   `repositories/transactions.py::search`, then wraps the rows in `TransactionPage`
   (`items`, `page`, `page_size`, `total`, `total_pages`).
5. The page renders `TransactionTable` and `Pagination` from the response.

## A purchase, end to end

1. The network calls `POST /authorizations` with an `auth_id`.
2. `services/authorization.py::authorize` returns the earlier decision for a repeated `auth_id`,
   otherwise checks the account, the card and available credit (`services/balances.py`) and stores
   a `pending` transaction (a hold) or a `declined` one.
3. When the purchase settles, the network calls `POST /transactions/{id}/post`; the transaction
   becomes `posted` and moves from "pending holds" into the posted balance.
4. Refunds (`POST /transactions/{id}/refunds`) create a negative, already-posted transaction that
   points at the original purchase.
5. Each month `POST /accounts/{id}/statements` totals the period (`services/statements.py`).

## Data model

| Table | Key columns |
|---|---|
| customers | id, name, email |
| accounts | id, customer_id, credit_limit_cents, apr_bps, statement_day, status |
| cards | id, account_id, last4, kind (physical/virtual), status (active/frozen/closed) |
| transactions | id, account_id, card_id, kind (purchase/refund), amount_cents, status, auth_id, idempotency_key, original_txn_id, created_at, posted_at |
| payments | id, account_id, amount_cents, status, source, scheduled_for, completed_at |
| statements | id, account_id, period_start, period_end, totals, interest_cents, minimum_due_cents, due_date |
| disputes | id, transaction_id, reason, status |

There are no migrations: tables are created by `init_db()` at startup. If you add a column,
delete `card_portal.db` and run `python -m app.seed` again.
