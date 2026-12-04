## Level 1: a fixed window per client

Each client may make at most `limit` allowed requests in each window of `window` seconds. Windows
are fixed blocks that start at 0: `[0, window)`, `[window, 2 * window)`, and so on. Until
`set_limit` is called, the limit is 5 requests per 60 seconds.

- `set_limit(timestamp, limit, window)` sets the limit for every client and resets every client's
  count. Returns nothing.
- `allow(timestamp, client)` returns `true` and counts the request if the client has made fewer
  than `limit` allowed requests in the current window; otherwise returns `false`. Rejected requests
  are not counted.
- `used(timestamp, client)` returns how many allowed requests the client has made in the current
  window.

**Example**

```text
set_limit(0, 2, 10)
allow(8, "ana")    -> true
allow(9, "ana")    -> true
allow(9, "ana")    -> false
allow(10, "ana")   -> true      a new window started at 10
used(19, "ana")    -> 1
used(20, "ana")    -> 0
```
