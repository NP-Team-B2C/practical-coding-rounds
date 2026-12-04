# Lakeside Card Portal

Customer-facing portal for Lakeside Financial credit cards. Cardholders see balances, transactions,
cards, statements and payments. The card network calls the same API to authorize and settle
purchases.

> Practice codebase for AI-assisted coding interviews. The company and data are fictional.

| Folder | What it is | Read next |
|---|---|---|
| `backend/` | Python FastAPI service, SQLAlchemy models, SQLite | `backend/README.md` |
| `frontend/` | React + TypeScript single-page app built with Vite | `frontend/README.md` |
| `docs/` | Architecture, business rules and API reference | `docs/ARCHITECTURE.md` |

## Run it

```bash
# terminal 1: API on http://localhost:8000 (interactive docs at /docs)
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed                                    # demo customer, account 1
uvicorn app.main:app --reload --port 8000

# terminal 2: web app on http://localhost:5173
cd frontend
npm install
npm run dev
```

## Test it

```bash
cd backend && python -m pytest          # API and business logic
cd frontend && npm test                 # components and utilities (Vitest)
cd frontend && npm run typecheck        # TypeScript
```

## Where things live

- Business rules (balances, statements, interest, refunds, disputes): `backend/app/services/`
- HTTP endpoints: `backend/app/api/`
- Database queries: `backend/app/repositories/`
- The JSON contract: `backend/app/schemas.py` and `frontend/src/api/types.ts` (keep them in step)
- Pages and components: `frontend/src/pages/`, `frontend/src/components/`
