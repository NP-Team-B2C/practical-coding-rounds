## Level 3: expiry

- `set_with_ttl(timestamp, key, value, ttl)` works like `set`, but the key expires: it exists at
  every timestamp `t` with `timestamp <= t < timestamp + ttl`. `ttl` is at least 1. Returns nothing.
- `ttl(timestamp, key)` returns the key's remaining lifetime (its expiry time minus `timestamp`),
  `-1` if the key has no expiry, or null if the key does not exist.

Expired keys no longer exist for any operation: `get` returns null, `delete` returns `false`,
`count` and `scan` leave them out, and `incr` treats them as missing.

- A plain `set` removes any expiry; `set_with_ttl` on an existing key replaces its value and expiry.
- `incr` on a live key keeps that key's expiry. On a missing or expired key it creates a key with
  no expiry.

**Example**

```text
set_with_ttl(10, "session", "abc", 5)
get(14, "session")    -> "abc"
ttl(14, "session")    -> 1
get(15, "session")    -> null
```
