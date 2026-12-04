## Level 4: transactions

- `begin(timestamp)` opens a transaction. Transactions can be nested. Returns nothing.
- `rollback(timestamp)` undoes every change made since the matching `begin` (new values,
  deletions, counters and expiries) and closes that transaction. Returns `true`, or `false` if no
  transaction is open.
- `commit(timestamp)` closes the innermost transaction and keeps its changes. If an outer
  transaction is still open, the changes become part of it, so rolling back the outer transaction
  undoes them too. Returns `true`, or `false` if no transaction is open.

Operations inside a transaction see the transaction's own changes. Expiry still follows the
timestamps: rolling back restores each key's value and expiry time as they were at `begin`, so a key
whose restored expiry time has already passed does not come back.

**Example**

```text
set(1, "a", "1")
begin(2)
set(3, "a", "2")
begin(4)
delete(5, "a")       -> true
rollback(6)          -> true
get(7, "a")          -> "2"
rollback(8)          -> true
get(9, "a")          -> "1"
commit(10)           -> false
```
