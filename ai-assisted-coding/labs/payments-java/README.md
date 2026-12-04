# Lakeside Payments Service

Moves money between Lakeside deposit accounts: standard and instant transfers, fees, daily
limits, idempotent retries and a ledger per account. Java 17 and Spring Boot 3.

> Practice codebase for AI-assisted coding interviews. The company and data are fictional.

## Build, test, run

```bash
./mvnw test                  # JUnit 5 + MockMvc (Windows: mvnw.cmd test)
./mvnw spring-boot:run       # http://localhost:8080 with demo accounts ACC-1001 and ACC-1002
```

Needs a JDK 17 or later. The first build downloads Maven and the dependencies (a few minutes).

## Layout

```
src/main/java/com/lakeside/payments/
  PaymentsApplication.java
  domain/       Account, Transfer, LedgerEntry, statuses
  repository/   in-memory repositories (Postgres in production, same methods)
  service/      TransferService (all transfer rules), FeeCalculator, AccountService, TimeSource
  web/          controllers, JSON views (money as strings), ApiExceptionHandler
  error/        ApiException -> {"error": code, "message": ...}
src/test/java/com/lakeside/payments/
  ApiTestSupport.java   base class: MockMvc, helpers, fresh accounts per test, frozen clock
```

## API

| Method | Path | Notes |
|---|---|---|
| GET | /accounts/{id} | balance, daily limit, status |
| GET | /accounts/{id}/ledger?limit=50 | newest first |
| POST | /transfers | body `{fromAccountId, toAccountId, amount, instant}`; header `Idempotency-Key` required; 201, or 200 for a retry |
| GET | /transfers/{id} | |

Money is a string with two decimals in JSON (`"125.50"`). Errors are
`{"error": "<code>", "message": "<text>"}` with HTTP 404, 409 or 422. See `docs/RULES.md`.
