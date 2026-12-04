# Rewards rules

Owned by the rewards product team. Ask before changing a rule.

## Earning
- Points = whole dollars of the purchase x the category multiplier. $12.99 counts as 12 dollars.
- Multipliers: dining 3x, travel 2x, groceries 2x. **Every other category earns 1 point per
  dollar.** Categories are matched case-insensitively.
- The card platform sends each posted purchase once, but **retries after timeouts**. A purchase id
  that was already processed for a member returns the first result (HTTP 200, `duplicate: true`)
  and earns nothing new.
- Purchases dated in the future are rejected; dates are UTC calendar days.

## Expiry
- Points earned on a day expire on the same date one year later. Points earned on 2026-03-15 can
  be used through 2027-03-14 and **cannot be used on 2027-03-15** or after.
- The balance is the remaining points of lots that have not expired today (UTC).
