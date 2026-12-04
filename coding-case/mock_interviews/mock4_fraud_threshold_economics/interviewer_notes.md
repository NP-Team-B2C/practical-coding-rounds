# Mock 4 interviewer notes (coach or practice partner only)

## Stage 1
Accuracy is the wrong objective: about 1.1% of transactions are fraud, so "block nothing" is
98.9% accurate. Errors have different dollar costs, and fraud costs scale with the amount.
Choose the threshold that minimises expected cost (or maximises profit) subject to operational
constraints, then monitor it.

## Stage 2: bugs
1. Picks the threshold by accuracy.
2. Fraud loss uses a count times a $100 constant instead of actual amounts.
3. Recovery is applied backwards (`x RECOVERY_RATE` instead of `x (1 - RECOVERY_RATE)`).
4. False-positive cost ignores the lost interchange on the amount.
5. Flagged rate divides by fraud count instead of all transactions.
6. Uses `score > t` but the policy says at or above.

## Stage 3 answers (model A; scale factor 2,500 to annual, 50M transactions)
| Policy | Threshold | Cost per 1,000 txns | Annual | Recall | Precision | Flagged |
|---|---|---|---|---|---|---|
| Block nothing | none | $1,665.32 | $83.3M | 0% | n/a | 0% |
| Fixed | 0.50 | $368.58 | $18.4M | 82.0% | 74.8% | 1.19% |
| Max accuracy (draft) | 0.55 | $464.76 | $23.2M | 75.1% | 87.2% | 0.94% |
| **Min cost** | **0.42** | **$282.80** | **$14.1M** | 91.7% | 48.5% | 2.05% |
The min-cost threshold accepts lower precision because a missed fraud costs far more than a false
block. Cost per 1,000 transactions is a transaction-weighted average of the per-transaction costs.

## Stage 4 reveal
Fraud operations can work at most **1.0%** of transactions (blocked transactions create cases).
Answer: min cost at 0.42 flags 2.05%, which is infeasible. Within capacity the best threshold is
**0.55: $23.2M a year**. Lifting capacity to about 2% would save about **$9.1M a year**: ask what extra
analysts or automation would cost; that is the real decision.

## Stage 5 reveals and answers
Serving cost per 1,000 inferences: A **$0.05**, B **$2.00** (B needs GPUs): $2.5K vs $100K a year.
Model B within 1% capacity: threshold **0.54**, cost **$12.1M**; unconstrained 0.40, $4.3M.
Total including serving, within capacity: **A $23.2M, B $12.2M: B saves about $11.0M a year.**
Extra constraint to reveal: B's p99 latency is 85 ms; the authorisation budget for the model is 50 ms.
Strong answers: B is worth it, but not inline as is. Options: optimise B (distillation, quantisation,
batching on GPU), run A inline and B on the subset A scores above a low threshold (a cascade), or move
some decisions to step-up authentication instead of a hard block. Check model risk approval for B,
fairness and adverse-impact review, and a shadow deployment before switching.

## Stage 6
Recommend B in a cascade (or after latency work), threshold tuned to the 1% capacity (re-tune as
capacity changes), monitor fraud basis points, false-positive rate, case volume against capacity,
score distribution drift (PSI) and delayed-label performance once chargebacks arrive (weeks later).
Revisit when capacity, fraud patterns or the cost inputs change.

## Rubric (1 to 4 each)
Rejects accuracy with a reason; dollar-weighted costs; correct sweep; handles the capacity
constraint; total cost of ownership including serving; latency and risk thinking; recommendation.
