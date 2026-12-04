## Level 1: basic operations

- `set(timestamp, key, value)` stores `value` under `key`, replacing any previous value. Returns
  nothing.
- `get(timestamp, key)` returns the value stored under `key`, or null if there is none.
- `delete(timestamp, key)` removes `key`. Returns `true` if the key existed, `false` otherwise.
- `count(timestamp)` returns how many keys are stored.

Keys are case-sensitive: `Key` and `key` are different keys.

**Example**

```text
set(1, "name", "ada")
get(2, "name")      -> "ada"
get(3, "city")      -> null
delete(4, "name")   -> true
delete(5, "name")   -> false
count(6)            -> 0
```
