# Card Portal API (backend)

FastAPI + SQLAlchemy 2 + SQLite. Python 3.10 or later.

## Layout

```
app/
  main.py            app factory, error handler, router registration
  config.py          policy constants (categories, rewards, due-date days, page sizes)
  clock.py           current time (naive UTC); tests freeze it
  db.py              engine, session dependency, init_db()
  models.py          ORM models: Customer, Account, Card, Transaction, Payment, Statement, Dispute
  schemas.py         request/response bodies (the JSON contract)
  errors.py          domain errors -> {"error": code, "message": ...}
  seed.py            demo data (python -m app.seed)
  api/               one router per area; thin: parse input, call a service, shape output
  services/          business rules (authorization, balances, refunds, statements, payments, ...)
  repositories/      SQL queries
  utils/             money and date helpers
tests/               pytest suite; conftest.py has the factory and a frozen clock
```

## Conventions

- Money is integer cents. Purchases are positive, refunds and credits negative. Never use floats.
- Datetimes are naive UTC. Use `app.clock.now()` / `clock.today()`, never `datetime.now()`.
- Services raise `NotFound`, `ValidationFailed` or `Conflict` from `app.errors`; the API layer does
  not build error responses itself.
- Services commit their own unit of work (`session.commit()` at the end of a write).
- A business decline (for example an authorization over the limit) is a normal 200 response with
  `approved: false` and a `reason`, not an HTTP error.

## Tests

`python -m pytest` runs everything (about 50 tests, under 5 seconds). The clock is frozen at
2026-03-20 12:00 UTC. Use the `factory` fixture to create rows and `client` to call the API.
