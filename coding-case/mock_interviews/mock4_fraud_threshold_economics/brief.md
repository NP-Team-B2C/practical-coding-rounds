# Mock 4: Fraud model threshold economics (ML meets the P&L)

**Format to rehearse:** 60 minutes, interviewer-led. Your partner holds `interviewer_notes.md`.

## Stage 1: framing (about 6 minutes)
A card-not-present fraud model scores every transaction from 0 to 1. Policy: **block when the
score is at or above a threshold.** The modelling team picked the threshold that maximises
accuracy. The fraud strategy lead thinks that is wrong. Who is right, and how would you choose?

## Stage 2: read the draft (about 10 minutes)
`threshold_analysis.py` and `data/scored_txns.csv` (20,000 scored transactions, one year of this
product line in miniature: amount, fraud label, scores from model A and model B). Business inputs:
- Fraud that gets through costs its amount, less 20% recovered.
- A wrongly blocked good transaction costs $4.75 (servicing plus expected attrition) plus the 2%
  interchange we lose on it.
- A correctly blocked fraud costs $4.00 to handle.
What is wrong with the draft?

## Stage 3: choose the threshold (about 15 minutes)
Write (or precisely describe) the corrected evaluation and sweep. For model A, compare: block
nothing, threshold 0.50, the max-accuracy threshold, and the minimum-cost threshold. Report cost per
1,000 transactions (a weighted average), recall, precision and the share of transactions flagged.

## Stage 4: new information (about 12 minutes)
Your partner will give you an operations constraint. Re-optimise.

## Stage 5: a better model (about 12 minutes)
Model B separates fraud better but is more expensive to serve. Your partner will give you serving
costs and one more constraint. Should we switch?

## Stage 6: recommendation (about 5 minutes)
One minute: threshold, model, what to monitor after launch, and when to revisit the decision.
