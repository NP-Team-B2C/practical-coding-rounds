# FEAT-01: Cancel an order within 30 minutes

**Type:** feature  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

Customers often notice a mistake right after ordering. Let them cancel quickly.

## Requirements
1. `POST /orders/:id/cancel` cancels a `placed` order and returns it with `status: "cancelled"`,
   `cancelledAt` (ISO timestamp) and `refundCents` equal to the order total.
2. Only within 30 minutes of `placedAt` (exactly 30:00 is still allowed; use the shared clock and
   `CANCELLATION_WINDOW_MINUTES`).
3. Cancelling puts every line's units back in stock.
4. Errors (HTTP 409): already cancelled -> `already_cancelled`; any other non-placed status ->
   `not_cancellable`; too late -> `cancellation_window_closed`. Unknown order -> 404. When a
   cancellation is refused, nothing changes.

## Done when
- The endpoint works as described, with tests; `npm test` and `npm run typecheck` pass.
