# API rate limiter

Build the rate limiter that sits in front of an API and decides, request by request, whether a
client may go ahead. The interviewer will add requirements level by level, so keep the design easy
to change.

**Conventions for every level**

- Every method takes a `timestamp` in seconds (an integer) as its first argument. Timestamps never
  decrease from one call to the next, but several calls can share a timestamp.
- Client ids and routes are non-empty strings without spaces, such as `ana` or `/login`.
- "null" means `None` in Python and `null` in TypeScript and Java. In Go, return `(value, false)`.
- Method names: this spec uses Python's snake_case. In TypeScript and Java use camelCase
  (`allow_route` becomes `allowRoute`); in Go use exported PascalCase (`AllowRoute`).
- Run the tests with `python pair.py check`.
