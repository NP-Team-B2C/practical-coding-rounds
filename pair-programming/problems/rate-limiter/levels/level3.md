## Level 3: sliding windows

Fixed windows let a client send `2 * limit` requests in a moment: `limit` just before a window
ends and `limit` just after. A sliding window fixes that.

- `set_mode(timestamp, mode)` switches between `"fixed"` (the default) and `"sliding"`, and resets
  every count (overall and per route). Returns nothing.
- In sliding mode, a request at time `t` passes a limit if fewer than `limit` requests counted for
  that limit were allowed at times in `(t - window, t]`: after `t - window`, up to and including
  `t`. This applies to the overall limit and to route limits.
- In sliding mode, `used` and `used_route` count the allowed requests in `(t - window, t]`.

Everything else from levels 1 and 2 still applies.

**Example**

```text
set_limit(0, 2, 10)
set_mode(0, "sliding")
allow(8, "ana")     -> true
allow(9, "ana")     -> true
allow(10, "ana")    -> false     8 and 9 are still within (0, 10]
allow(18, "ana")    -> true      only 9 is within (8, 18]
```
