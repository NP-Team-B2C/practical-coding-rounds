# Interviewer notes: key-value store

For the person playing the interviewer. The candidate should not read this before the session.

**Timing for a 60-minute mock:** level 1 by about minute 15, level 2 by 30, level 3 by 45. Reveal
level 4 only if there are at least 10 minutes left; otherwise discuss it.

## Level 1: basic operations

- **Good questions:** What does `get` return for a missing key? Are keys case-sensitive? Does
  `set` return anything? Is the timestamp used yet?
- **Good design:** a dictionary or map from key to value. Saying "I'll keep the timestamp
  parameter even though I don't use it yet" is a good sign.
- **Common slips:** `delete` returning `true` for a missing key; `count` not going down after a
  delete.
- **Nudge if stuck:** "Which data structure gives you lookups by key?"

## Level 2: scans and counters

- **Good questions:** Text order or numeric order for the scan? What counts as an integer? What
  happens to a non-integer value?
- **Common slips:** sorting numerically (`user:2` before `user:10`); loose integer parsing.
  JavaScript's `parseInt("5x")` returns 5 and `Number("")` returns 0; Python's `int()` accepts
  `" 5"` and `"5_000"`; Java's `parseLong` and Go's `Atoi` accept `+5`. A strong candidate checks
  the format explicitly.
- **Discussion:** scan is O(n log n) here. How would you make it faster if scans were frequent?
  (A sorted structure: TreeMap, a sorted list with binary search, or a trie: O(log n + k).)

## Level 3: expiry

This is the first design change. Watch how the candidate absorbs it.

- **Strong:** changes the stored value to an entry (value plus expiry time) and sends every read
  through one helper that decides whether a key is alive. Says this before coding.
- **Weak:** adds an expiry check to `get` only, so `count`, `scan` and `delete` still see expired
  keys; or keeps a second map of expiry times that drifts out of sync with the first.
- **Edge cases to probe:** `ttl` for a key without expiry (-1) versus a missing key (null); `set`
  clearing an expiry; `incr` keeping it.
- **Discussion:** lazy expiry (check on read, as here) versus active expiry (a background sweep).
  Redis does both. What is the memory cost of lazy-only?

## Level 4: transactions

- **Approaches, all fine in an interview:**
  1. Snapshot: copy the whole map on `begin`; `rollback` restores the copy. Simple and correct,
     O(n) per `begin`. This is the reference solution.
  2. Undo log: on the first write to a key inside a transaction, remember its previous entry (or
     "absent"); `rollback` replays the log backwards; a nested `commit` merges its log into the
     parent's.
  3. Layers: each open transaction holds only its changes, with tombstones for deletes; reads
     check the layers from the innermost outwards.
- **Common slips:** a nested `commit` that writes straight to the base store (the outer
  `rollback` can no longer undo it); `rollback` that forgets deleted keys or expiry times.
- **Discussion:** cost of each approach for many keys and few changes; what isolation would mean
  with two clients; how a real database makes commits durable (a write-ahead log).
