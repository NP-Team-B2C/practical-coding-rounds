# Card Portal web app (frontend)

React 19 + TypeScript + Vite. Tests use Vitest and Testing Library. Node 20.19+ or 22.12+.

## Layout

```
src/
  main.tsx, App.tsx        entry point and tab navigation
  config.ts                API base (/api) and the current account id (?account=<id>)
  api/client.ts            every call to the backend goes through here
  api/types.ts             TypeScript copies of backend/app/schemas.py
  hooks/useAsync.ts        loading / error / reload state for API calls
  pages/                   one component per tab: Dashboard, Transactions, Cards, Statements, Payments
  components/              tables, tiles, forms, badges
  utils/money.ts           formatCents, parseDollarsToCents
  utils/dates.ts           formatDate (UTC)
```

In development, `vite.config.ts` forwards `/api/*` to `http://localhost:8000/*`, so start the
backend first.

## Commands

```bash
npm run dev         # http://localhost:5173
npm test            # unit tests once
npm run typecheck   # tsc --noEmit
```
