# BUG-04: Statement interest is lower than finance expects: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`interest_for_period` in `backend/app/services/statements.py` counts days as
`(end - start).days`. For an inclusive period (February 16 to March 15) that is 27, not 28, so
every statement is short one day of interest. `utils/dates.py::days_inclusive` exists for this.

## How to find it quickly

1. Restate the formula from BUSINESS_RULES.md ("Interest"): unpaid x APR x days / 365, days
   counting both ends, rounded half up.
2. Recompute the report by hand: 100,000 x 0.24 x 28 / 365 = 1,841.10 -> $18.41.
   The portal's $17.75 = 1,775 = the same with 27 days. That points straight at the day count.
3. Path: `services/statements.py::interest_for_period`.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Finance says $1,000 unpaid at 24% APR for Feb 16 to Mar 15 should be $18.41 interest; we charge $17.75. Read interest_for_period in backend/app/services/statements.py and work out, step by step, which input explains the difference. Don't change code yet."
2. "Add a test that pins this example ($18.41) plus a 31-day and a 30-day period. Run it and show the failures."
3. "Fix the day count using the helper in app/utils/dates.py and run the whole suite."

## The change

```diff
--- a/backend/app/services/statements.py
+++ b/backend/app/services/statements.py
@@ -13,4 +13,5 @@
 from app.repositories import transactions as txn_repo
 from app.utils.dates import (
+    days_inclusive,
     end_of_day_exclusive,
     latest_closing_date,
@@ -73,5 +74,5 @@
     if unpaid == 0:
         return 0
-    days = (end - start).days
+    days = days_inclusive(start, end)
     return round_half_up(unpaid * apr_bps * days, 10_000 * config.DAYS_IN_YEAR)
```

## A regression test

```python
def test_interest_matches_finance_example():
    assert interest_for_period(100_000, 0, 2400, date(2026, 2, 16), date(2026, 3, 15)) == 1_841
    assert interest_for_period(100_000, 0, 2400, date(2026, 3, 16), date(2026, 4, 15)) == 2_038
```

## Explaining it in five minutes

- Symptom: interest consistently a little low, always in the customer's favour.
- Root cause: the period is inclusive at both ends, but the day count subtracted dates (27 instead
  of 28). Working the finance example backwards (1,775 = 27 days) found it in two minutes.
- Fix: `days_inclusive(start, end)`. Tests pin the finance example and 30/31-day periods.
- Impact: every interest-bearing statement was under-charged by one day; finance decides whether
  to correct past statements (usually not, since it favoured customers, but it must be disclosed).

## Follow-up questions

- **Why didn't the tests catch it?** The interest test only asserted interest > 0. Business math needs exact expected values from an independent source, like finance's model.
- **Is integer math enough here?** Yes: everything stays in integer cents and the single division rounds half up, so there is no float error.

## Traps

- Changing 365 to 360 or the rounding mode until the number happens to match.
- Fixing the test expectation to $17.75.

## Check your work

```bash
python drill.py check
```
