# Interviewer notes: loyalty points kata

For the person playing the interviewer, who is also the product owner in this kata.

**Timing for a 45-minute mock:** about 25 minutes of refactoring, then reveal level 2.

## Level 1: refactor without changing behaviour

- **Watch for:** running the tests before changing anything; small steps with a test run after
  each; renaming first (`t`, `c`, `a`, `d`); pulling the category multipliers into one table so
  purchases and refunds share it; turning the tier branches into data (bonus, cap, weekend
  promotion).
- **Red flags:** a big rewrite in one go, then a long debugging session; "fixing" odd behaviour
  (case-sensitive days, uncapped refunds, unknown tiers earning nothing) without asking. If the
  candidate asks you about a quirk, answer as the product owner: "Good catch. Keep it for now and
  add a note; we'll decide separately."
- **Good questions to ask the candidate:** "Which smell are you fixing first, and why?" "How do
  you know this step is safe?"

## Level 2: a new tier and a new category

- **If the refactoring went well,** platinum is one new entry in a tier table and dining one entry
  in the multiplier table, plus the tests. That is the payoff to point out in the debrief.
- **Discussion:** a characterization test pins `vip` (an unknown tier) to 0 points. What if a
  new requirement changes behaviour that a characterization test pinned? (Change the test on
  purpose, in the same commit as the feature, and say so in the review.)
