# Lakeside Rewards Service

Points for Lakeside card purchases: earning by merchant category, yearly expiry and member
balances. Go 1.22+, standard library only (no external modules).

> Practice codebase for AI-assisted coding interviews. The company and data are fictional.

## Run and test

```bash
go test ./...                 # unit and HTTP tests
go vet ./...
go run ./cmd/server           # http://localhost:8081, demo member M-1001
```

## Layout

```
cmd/server/main.go          wiring and demo data
internal/rewards/
  model.go                  Member, Lot (points earned on one day), Purchase, EarnResult
  rules.go                  earning rules: category multipliers, expiry
  service.go                Service: CreateMember, Earn, Balance, Member view; Error type
  store.go                  in-memory store guarded by a mutex (WithLock for read-modify-write)
  clock.go                  Clock interface, FixedClock for tests, Day() for UTC calendar days
internal/api/server.go      HTTP handlers (Go 1.22 method patterns), JSON errors
```

## API

| Method | Path | Notes |
|---|---|---|
| POST | /members | `{id, name}` -> 201; 409 `member_exists` |
| GET | /members/{id} | `pointsBalance` and usable lots, oldest first |
| POST | /members/{id}/purchases | `{purchaseId, amountCents, category, date}` -> 201, or 200 for a repeated purchase id |

Errors are `{"error": "<code>", "message": "<text>"}`. See `docs/RULES.md`.
