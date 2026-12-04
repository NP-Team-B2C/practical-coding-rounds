# Coding case rounds

Prep guide and practice pack for coding case interviews: a business problem you solve with numbers
and code, ending in a recommendation. The interviewer tells a short business story (a promotion, a
product feature, a pricing or risk decision), reveals facts when you ask, and watches you set up the
math, write and fix code, adapt when a fact changes and defend a decision with numbers. Capital One's
Power Day case round is the best-documented example; data science, analytics and consulting-analytics
interviews run close variants.

**Read the guide:** [PDF](Coding_Case_Guide.pdf) (opens here on GitHub) or
[Word](Coding_Case_Guide.docx) (download). The rest of this folder is its practice material: the
guide's six cases and ten practice problems as runnable Python with self-checks, every dataset,
Jupyter notebooks and four unseen mock interviews to run with a partner.

> Synthetic practice material: the companies, cases, rules and numbers are written for practice and
> are not any company's interview questions or data. Read the prep material your recruiter sends for
> the official description of your round.

## What the guide covers

- **Part A:** what the round tests and how it is likely scored, the **SOLVER** method, a
  clarifying-question playbook, the business math toolkit (weighted averages, unit costs, break-even,
  expected value, card economics), the Python toolkit (patterns, tracing, bugs, data quality,
  performance) and how to land a recommendation.
- **Part B:** six worked cases, each run as a 60-minute interview: interviewer card, hand math, tested
  code, a bug hunt, new-information twists and a model recommendation.
- **Part C:** ten practice problems and quick math drills.
- **Part D:** a mock-interview kit and scorecard, a 14-day plan, cheat sheets and sources.

## Quick start

```bash
cd coding-case
python cases/starter/case1_happy_hour.py         # self-check: PASS / FAIL / TODO for each part
# fill in the TODOs and re-run until every check passes, then run the whole case:
python cases/starter/case1_happy_hour.py --run
python cases/solutions/case1_happy_hour.py       # the full solution prints the numbers in the guide
python practice/starter/p01_average_of_averages.py
```

Python 3.9 or later, standard library only, so the code also runs in CoderPad, CodeSignal or any
plain editor. For notebooks, open `notebooks/Practice_Workbook.ipynb` in Jupyter or upload it to
Google Colab.

## What's here

| Folder | Contents |
|---|---|
| `cases/starter/` | Cases 1-6 with `# TODO` gaps. Running a file prints a PASS / FAIL / TODO self-check; add `--run` to run the whole case once your functions work. |
| `cases/solutions/` | The full, tested code shown in Part B of the guide. Add `--check` to see the self-check. |
| `practice/starter/` | P1-P10 with `# TODO` gaps; running a file runs its tests. P7 is a bug hunt: fix `monthly_summary()` in place. |
| `practice/solutions/` | Full solutions for P1-P10. |
| `data/` | Every dataset as CSV. The same data is embedded in the code, so the files are optional. |
| `notebooks/` | `Practice_Workbook.ipynb` (starters) and `Solutions.ipynb`, for Jupyter or Google Colab. |
| `mock_interviews/` | Four unseen 60-minute cases for a partner to run: candidate brief, interviewer notes, starter code with planted bugs, data and a solution. |

## The cases

**Worked cases** (in the guide; code in `cases/`):

| Case | Business question | Skills |
|---|---|---|
| 1 Juniper Coffee | Should a cafe run a half-price afternoon happy hour? | Weighted averages, unit cost, break-even, cannibalization, capacity step costs, bug hunt |
| 2 Virtual card numbers | Apply the rules, debug, extend: is the feature worth expanding? | Tracing, planted bugs, Luhn checksum, performance, break-even adoption |
| 3 Cashback rewards redesign | 2% flat or 3%/1% categories? | Messy data, account P&L, weighted portfolio average, capped-rewards bug |
| 4 Shipping cost | Cheapest carrier per order; volume discount; free shipping? | Constraints, cost of lateness, lookup tables, break-even |
| 5 Customer-service chatbot | Fix the routing code; is expanding the bot worth it? | Dry-run, rule order, security bug, break-even containment, build order |
| 6 Auto loans | Which loans to fund with a fixed budget? | Expected loss, break-even APR, dollar-weighted APR, greedy vs. exact selection |

**Mock interviews** (in `mock_interviews/`, for a partner to run):

| Mock | Business question | Skills |
|---|---|---|
| 1 Virtual card rules | Do virtual card numbers pay for themselves? | Trace a rule by hand, debug, write a similar method, weighted fraud rate, payback |
| 2 Cash-back redesign | Move the portfolio to 3/2/1 category rewards? | Messy data, weighted averages, break-even spend lift, profit-neutral rate |
| 3 AI servicing assistant | Build an LLM servicing assistant? | Token unit cost, weighted containment, payback, optimization vs. business value |
| 4 Fraud threshold economics | Which threshold and which model? | Cost-weighted threshold, capacity constraint, serving cost, latency |

Virtual cards, cash-back rewards and an AI assistant appear in both sets with different rules, data
and numbers, so the mocks still give you fresh material after the guide.

## How to prepare

1. **Learn the method.** Read Part A of the guide.
2. **Work the six cases.** For each case in Part B, do the math by hand, fill in the starter file in
   `cases/starter/`, then compare with `cases/solutions/` and the guide's recommendation.
3. **Drill.** Do the ten practice problems in `practice/starter/` and the quick math drills in Part C.
4. **Rehearse.** Run the mock interviews with a partner as timed dress rehearsals, and score yourself
   with the scorecard in Part D. Part D also has a 14-day plan.

To run a mock, the candidate gets only the mock's `brief.md` and starter code. The partner reads
`interviewer_notes.md`, runs a 60-minute session that reveals information only when asked or at the
stage marked, and debriefs with the rubric at the end of the notes. Then run the solution together:

```bash
cd mock_interviews/mock1_virtual_card_rules
python solution/solution.py
```

The skills carry over to the other practical rounds in this repository:
[`../ai-assisted-coding/`](../ai-assisted-coding/) and [`../pair-programming/`](../pair-programming/).
