# Interviewer notes: API rate limiter

For the person playing the interviewer. The candidate should not read this before the session.

**Timing for a 60-minute mock:** level 1 by about minute 15, level 2 by 30, level 3 by 45, then
level 4 or a discussion.

## Level 1: a fixed window per client

- **Good questions:** Do windows start at 0 or at the client's first request? What is the default
  limit? Do rejected requests count? Can several requests share a timestamp?
- **Design choices:** a counter per (client, window number), or a list of request times per
  client. Both work for level 1. Counters are simpler; the list makes level 3 easier. Either way,
  ask the candidate why.
- **Common slips:** counting rejected requests; resetting the count at `timestamp % window == 0`
  only (misses windows with no request at their first second).

## Level 2: route limits

- **The key rule:** a request must pass both limits before it counts toward either. Check both,
  then record both.
- **Common slips:** recording the overall count before checking the route, so a rejected route
  request still uses up the client's quota; returning 0 instead of null from `used_route` for a
  route without a rule.
- **Probe:** "What happens to the counts if I change a route's rule?" (They reset.)

## Level 3: sliding windows

- **Design change for candidates with counters:** a sliding window needs the request times (or an
  approximation). Watch whether they refactor the storage cleanly or bolt on a second structure.
- **Boundary:** `(t - window, t]`. A request exactly `window` seconds ago no longer counts.
- **Discussion:** memory: drop times that can no longer count. The sliding-window counter
  approximation (two fixed windows, weighted) and the token bucket as alternatives.

## Level 4: rejection reports and bans

- **Common slips:** resetting rejection totals on `set_limit` or `set_mode`; counting banned
  requests toward the limits; ranking ties in the wrong order; including clients with zero
  rejections.
- **Discussion:** how to run this across many servers (a shared store such as Redis with atomic
  increments and expiry, or per-node limits); clock skew; idle clients and memory; what the API
  should tell a rejected client (HTTP 429 and a `Retry-After` header).
