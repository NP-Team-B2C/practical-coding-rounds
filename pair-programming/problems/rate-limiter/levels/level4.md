## Level 4: rejection reports and bans

- `rejected(timestamp, client)` returns how many of the client's requests have been rejected since
  the start, by `allow` or `allow_route`. `set_limit`, `add_route` and `set_mode` do not reset it.
- `top_rejected(timestamp, n)` returns up to `n` clients with the most rejections, as
  `client(count)` items joined by `", "`: most rejections first, ties in alphabetical order. Clients
  with no rejections are left out. Returns an empty string if no request has been rejected.
- `ban(timestamp, client, duration)` bans the client from `timestamp` until just before
  `timestamp + duration`. Every request from a banned client is rejected (and counted as a
  rejection) without using up any limit. A new ban for the same client replaces the old one.
  Returns nothing.

**Example**

```text
set_limit(0, 5, 60)
allow(1, "ana")          -> true
ban(2, "ana", 10)
allow(3, "ana")          -> false
allow(12, "ana")         -> true      the ban ended at 12
rejected(13, "ana")      -> 1
top_rejected(14, 3)      -> "ana(1)"
```
