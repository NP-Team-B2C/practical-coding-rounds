# FEAT-01: Reverse a transfer within 24 hours

**Type:** feature  **Time:** about 25 minutes, then 5 minutes explaining  **Area:** backend

Customers sometimes send money to the wrong account of their own. Support wants a reversal.

## Requirements
1. `POST /transfers/{id}/reverse` reverses a completed transfer and returns it with
   `status: "REVERSED"`.
2. Only within 24 hours of the transfer's `createdAt` (exactly 24 hours is still allowed).
3. Money: the receiver gives back the amount; the sender gets back the amount **and the fee**; the
   fee account gives back the fee. Write ledger entries for each change, like a transfer does.
4. Refuse with HTTP 409 when: already reversed (`already_reversed`); more than 24 hours old
   (`reversal_window_closed`); the receiver's balance is below the amount
   (`insufficient_funds_for_reversal`). Unknown transfer: 404. When refused, nothing changes.
5. Reversed transfers no longer count toward the sender's daily limit.

## Done when
- The endpoint works as described, with tests; `./mvnw test` passes.
