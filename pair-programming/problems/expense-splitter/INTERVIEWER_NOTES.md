# Interviewer notes: expense splitter

For the person playing the interviewer. The candidate should not read this before the session.

**Timing for a 60-minute mock:** level 1 by about minute 15, level 2 by 30, level 3 by 40, then
level 4. Level 4 is where the earlier design choice pays off or costs time.

## Level 1: equal splits

- **Good questions:** Integers in cents? Who gets the leftover cent? Can the payer be outside the
  group? What makes an expense invalid, and does it use an id?
- **Design choice:** a map of running balances is enough for levels 1 to 3. A list of expenses
  (events) is needed for level 4. A candidate who asks "will we need history?" or keeps both is
  thinking ahead; either way, ask why.
- **Common slips:** floating point; the leftover cent going to the payer or the first participant
  in input order; using up an id on an invalid expense.

## Level 2: shares and payments

- **Common slips:** the sign of a payment (the sender's balance goes **up**); not validating
  `name:weight` items; distributing leftover cents by weight instead of alphabetically.
- **Probe:** "Show me with numbers that the balances still add up to zero." It is a good
  invariant to test.

## Level 3: settling up

- **Common slips:** changing the real balances while working out the settlement; tie order;
  looping forever when balances do not add up to zero (a bug elsewhere).
- **Discussion:** the greedy method is simple and uses at most n - 1 payments. Finding the
  minimum number of payments is much harder (it is related to subset sum), so greedy is a fine
  product choice.

## Level 4: undo and history

- **The design test:** with only running balances, `undo` needs the expense's effect and
  `balance_at` needs the history. Strong candidates say "I need to keep the events" and refactor,
  then recompute balances from the events. Keeping a per-expense list of deltas makes undo a flag.
- **Common slips:** undo also hiding payments; `balance_at` counting expenses after `at`; reusing
  ids.
- **Discussion:** recomputing from events is O(events) per query. How would you cache balances
  and keep undo cheap? (Keep running balances and apply the reverse deltas on undo; snapshots for
  `balance_at`.) This is the idea behind event sourcing.
