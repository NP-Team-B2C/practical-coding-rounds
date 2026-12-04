# Mock 2 interviewer notes (coach or practice partner only)

## Stage 1
Profit per segment = spend x (interchange rate - reward rate) (+ interest and fees, out of scope).
The redesign changes the reward rate through the category mix and may change spend (lift) and
accounts (acquisition, attrition). Stakeholders: Marketing (growth), Finance (margin), Risk
(spend lift from revolvers changes credit loss), customers (perceived value, change fatigue).

## Stage 2: problems to find
Code:
1. `int("120,000")` crashes (thousands separator).
2. `"35%".strip("%")` gives 35, while other rows hold 0.35: mixed scales.
3. Missing accounts silently become 0 (Small business owners).
4. Duplicate Families row is counted twice.
5. `proposed_rate` ignores the shares: it is a simple average of 3, 2, 1 = 2.0% for every segment.
6. `annual_spend` is monthly spend x accounts: missing x 12.
Data: Retiree shares sum to 0.95 (ask: what is the other 5%?); Small business owners accounts missing
(ask); duplicate row.
Reveal when asked: Small business owners have **150,000** accounts. The Retiree gap is **travel**,
which earns the "everything else" rate (treat it as other: 0.60).

## Stage 3 answers (flat 2.0% interchange)
| Segment | Annual spend | New rate | Rewards change | Profit old | Profit new | Break-even lift |
|---|---|---|---|---|---|---|
| Students | $0.94B | 1.95% | +$4.2M | $4.7M | $0.5M | +900% |
| Young professionals | $10.94B | 1.80% | +$32.8M | $54.7M | $21.9M | +150% |
| Families | $28.08B | 1.62% | +$33.7M | $140.4M | $106.7M | +31.6% |
| Retirees | $5.04B | 1.50% | $0.0M | $25.2M | $25.2M | 0% |
| Small business owners | $5.76B | 1.40% | -$5.8M | $28.8M | $34.6M | -16.7% |
| **Portfolio** | **$50.76B** | **1.628%** | **+$65.0M** | **$253.8M** | **$188.8M** | |
Break-even lift = old margin / new margin - 1, where margin = interchange - reward rate.
Example: Families old margin 0.50%, new 0.38%: 0.50 / 0.38 - 1 = 31.6%.

## Stage 4 reveals
Interchange by category: dining 2.2%, grocery 1.6%, other 2.0%.
Expected spend lift: Students +10%, Young professionals +12%, Families +6%, Retirees 0%, Small
business owners -3% (some move spend to a business card).
Answers: weighted interchange Students 1.970%, Young professionals 1.980%, Families 1.872%,
Retirees 1.900%, Small business owners 1.990%. Profit old $209.8M, new $150.4M, **change -$59.4M a
year** even with the lift. Families now need +47.6% lift to break even (grocery interchange is low,
and the new card pays 2% on it).

## Stage 5
Profit-neutral dining rate at the expected lifts (grocery 2%, other 1%): **2.34%**.
Strong recommendation: do not migrate the whole portfolio. Options: launch the category card for
new acquisition only (its economics depend on new accounts, which we have not been given: ask for
them), cap the 3% dining rate, cut grocery to 1.5%, or target segments with high dining share and
high interchange. Next analysis: acquisition volume and cost, attrition of the existing book, credit
loss on incremental revolving spend, and a test-and-learn rollout.
Stakeholder points: Marketing wants growth (show the acquisition case); Finance sees -$59M; Risk asks
whether incremental spend comes from revolvers; customers dislike losing a flat rate they chose.

## Rubric (1 to 4 each)
Data and code problems found; weighted averages correct; break-even logic; adapts to new data;
asks for missing data instead of guessing; recommendation with numbers and stakeholder view.
