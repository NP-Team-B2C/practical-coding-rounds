## Level 4: undo and history

- `undo(timestamp, expense_id)` cancels an expense, as if it had never been recorded: it no longer
  counts in any balance, in the past or now, or in `settle_up`. Returns `true`, or `false` if
  there is no such expense or it was already cancelled. Ids are never reused.
- `balance_at(timestamp, name, at)` returns the person's balance counting only the expenses and
  payments recorded at timestamps up to and including `at`. Cancelled expenses never count.
  Returns null for an unknown name.

**Example**

```text
add_expense(10, "ana", 1000, "ana,ben")   -> "e1"
pay(20, "ben", "ana", 200)                -> true
add_expense(30, "ben", 600, "ana,ben")    -> "e2"
balance_at(40, "ana", 25)                 -> 300
balance_at(41, "ana", 30)                 -> 0
undo(42, "e2")                            -> true
balance(43, "ana")                        -> 300
```
