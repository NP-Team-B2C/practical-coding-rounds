# Key-value store

Build an in-memory key-value store, a tiny version of the caches and databases that sit behind
most web services. The interviewer will add requirements level by level, so keep the design easy
to change.

**Conventions for every level**

- Every method takes a `timestamp` (an integer) as its first argument. Timestamps never decrease
  from one call to the next. You will not need them until level 3.
- Keys and values are non-empty strings without spaces.
- "null" means `None` in Python and `null` in TypeScript and Java. In Go, return `(value, false)`.
- Method names: this spec uses Python's snake_case. In TypeScript and Java use camelCase
  (`set_with_ttl` becomes `setWithTtl`); in Go use exported PascalCase (`SetWithTtl`).
- Run the tests with `python pair.py check` (or the command in your workspace README).
