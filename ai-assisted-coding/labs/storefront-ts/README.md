# Harbor Storefront API

Backend for the Harbor & Co. online store: catalog, carts, coupons, checkout, orders and a small
warehouse API. TypeScript on Node with Express 5. Data lives in memory (`src/data/store.ts`); the
production version uses Postgres behind the same interface.

> Practice codebase for AI-assisted coding interviews. The company and data are fictional.

## Run and test

```bash
npm install
npm test            # Vitest + Supertest, about 20 tests
npm run typecheck   # tsc --noEmit
npm run dev         # http://localhost:3000 (seeded demo catalog)
```

Node 20.19+ or 22.12+.

## Layout

```
src/
  app.ts            createApp(store): routes + JSON error handler
  server.ts         starts the server with the seeded store
  config.ts         shipping, tax rates, limits (see docs/RULES.md)
  clock.ts          current time; tests freeze it
  errors.ts         AppError -> {"error": code, "message": ...}
  domain/types.ts   Product, Cart, Promotion, PriceBreakdown, Order
  data/store.ts     in-memory store (maps); data/seed.ts demo catalog and coupons
  services/         catalog, cart, promotions, pricing, checkout, orders
  routes/           products, carts, orders, admin (thin: parse input, call a service)
  utils/money.ts    integer-cent helpers
tests/              one file per area; tests/helpers.ts builds carts quickly
```

## API

| Method | Path | Notes |
|---|---|---|
| GET | /products?category=&q= | active products, by name |
| GET | /products/:sku | |
| POST | /carts | new empty cart |
| GET | /carts/:id | `{cart, pricing}` |
| POST | /carts/:id/items | `{sku, quantity}` adds units |
| PUT | /carts/:id/items/:sku | `{quantity}` sets the quantity; 0 removes the line |
| PUT | /carts/:id/coupon | `{code}`; `null` clears it |
| PUT | /carts/:id/ship-to | `{state}`, two letters |
| POST | /carts/:id/checkout | creates an order (201) |
| GET | /orders, /orders/:id | |
| GET | /admin/inventory | stock by SKU |
| POST | /admin/orders/:id/ship | |
