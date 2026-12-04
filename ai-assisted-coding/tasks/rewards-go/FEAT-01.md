# FEAT-01: Redeem points for a statement credit

**Type:** feature  **Time:** about 25 minutes, then 5 minutes explaining  **Area:** backend

## Requirements
1. `POST /members/{id}/redemptions` with body `{"points": 2500}` returns HTTP 201 and
   `{"id", "memberId", "points", "creditCents", "createdAt"}`. 100 points = $1.00, so
   `creditCents` equals `points`.
2. At least 2,500 points, in multiples of 100; otherwise HTTP 422 `invalid_points`.
3. Only usable (unexpired) points count. Asking for more than the balance is HTTP 409
   `insufficient_points`; redeeming exactly the balance is allowed. Unknown member: 404.
4. Spend points from the **oldest** usable lots first, so the points closest to expiring are used
   first. The balance in `GET /members/{id}` drops accordingly.
5. Two redemptions at the same time must not spend the same points twice.

## Done when
- The endpoint works as described, with tests; `go test ./...` and `go vet ./...` pass.
