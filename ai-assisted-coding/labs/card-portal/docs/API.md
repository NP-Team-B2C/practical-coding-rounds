# API reference

Interactive docs: run the backend and open http://localhost:8000/docs. Errors are
`{"error": "<code>", "message": "<text>"}` with HTTP 404, 409 or 422.

| Method | Path | Notes |
|---|---|---|
| GET | /health | liveness |
| GET | /customers/{id} | includes `account_ids` |
| GET | /accounts/{id} | |
| GET | /accounts/{id}/summary | balances, rewards, last statement |
| GET | /accounts/{id}/transactions | `status`, `q`, `page`, `page_size`; newest first |
| GET | /accounts/{id}/cards | |
| POST | /cards/{id}/freeze, /cards/{id}/unfreeze | closed cards cannot change (409) |
| POST | /cards/{id}/replace | closes the card, issues a new one (201) |
| POST | /authorizations | body: account_id, card_id, merchant, category, amount_cents, auth_id |
| POST | /transactions/{id}/post | settle a pending purchase |
| POST | /transactions/{id}/refunds | body: amount_cents; header `Idempotency-Key` required |
| GET, POST | /accounts/{id}/statements | POST body: optional `closing_date` |
| GET, POST | /accounts/{id}/payments | POST body: amount_cents, optional scheduled_for |
| POST | /payments/run-due | nightly job |
| POST | /disputes | body: transaction_id, reason |
| GET | /accounts/{id}/disputes | |
| GET | /accounts/{id}/rewards | |
