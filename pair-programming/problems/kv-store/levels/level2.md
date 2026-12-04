## Level 2: scans and counters

- `scan(timestamp, prefix)` returns every key that starts with `prefix`, with its value, as
  `key=value` items sorted by key (plain text order) and joined by `", "`. Returns an empty string
  if no key matches.
- `incr(timestamp, key, amount)` treats the value as an integer, adds `amount` (which can be
  negative), stores the result and returns the new value. A missing key counts as 0. If the
  current value is not an integer, return null and leave it unchanged. An integer is an optional
  minus sign followed by one or more digits (`-12`, `007`), nothing else (`1.5`, `5x`, `-` are not).

**Example**

```text
set(1, "user:2", "bo")
set(2, "user:10", "al")
set(3, "order:1", "x")
scan(4, "user:")        -> "user:10=al, user:2=bo"
incr(5, "visits", 3)    -> 3
incr(6, "visits", -1)   -> 2
incr(7, "user:2", 1)    -> null
```

Text order puts `user:10` before `user:2`, because the character `1` comes before `2`.
