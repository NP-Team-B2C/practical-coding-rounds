## Level 2: route limits

Some routes get their own, stricter limit, counted per client and route, with its own fixed
windows.

- `add_route(timestamp, route, limit, window)` sets the limit for `route` (replacing any earlier
  rule for that route) and resets the route's counts. Returns nothing.
- `allow_route(timestamp, client, route)` allows the request only if it passes the client's overall
  limit from level 1 **and** the route's limit, if the route has one. An allowed request counts
  toward both; a rejected request counts toward neither.
- `used_route(timestamp, client, route)` returns how many allowed requests the client has made to
  the route in the route's current window, or null if the route has no rule.

`allow` from level 1 still works and counts only toward the overall limit. `set_limit` resets the
overall counts but not the route counts.

**Example**

```text
set_limit(0, 3, 60)
add_route(0, "/pay", 1, 60)
allow_route(1, "ana", "/pay")    -> true
allow_route(2, "ana", "/pay")    -> false     the /pay limit is used up
allow(3, "ana")                  -> true
allow_route(4, "ana", "/home")   -> true      no rule for /home
allow(5, "ana")                  -> false     3 allowed requests this window
used_route(6, "ana", "/pay")     -> 1
```
