# Mock 2: Cash-back card redesign (weighted averages, break-even, messy data)

**Format to rehearse:** 60 minutes, interviewer-led, with numbers that change as you go.
Your partner holds `interviewer_notes.md`.

## Stage 1: framing (about 6 minutes)
A flat 1.5% cash-back card is losing applications to category cards. Marketing proposes:
**3% dining, 2% grocery, 1% everything else.** The bank earns **2.0% interchange** on purchase
spend. Leadership asks: "Should we switch the existing portfolio to the new structure?"
Lay out how you will decide. What drives profit here? Who cares about the answer?

## Stage 2: the analyst's model (about 12 minutes)
`rewards_model.py` and `data/segments.csv` are what the last analyst left. Read them (do not run
them yet). What will this code produce, what is wrong with it, and what is wrong with the data?
List the problems before fixing anything.

## Stage 3: the numbers (about 15 minutes)
For each segment and for the portfolio:
- the weighted average reward rate under the proposal,
- annual spend, annual rewards cost change, and profit under old and new structures,
- the spend lift each segment needs for the bank to break even on the change.
Write (or describe precisely) the corrected code.

## Stage 4: new information (about 12 minutes)
Your partner will give you interchange rates by category and the research team's expected spend
lift by segment. Re-run the analysis. What changes?

## Stage 5: options and recommendation (about 15 minutes)
- What dining rate would make the redesign profit-neutral at the expected spend lift?
- What would Marketing, Finance, Risk and the customer each say about your recommendation?
- Give a one-minute recommendation and the next analysis you would run.
