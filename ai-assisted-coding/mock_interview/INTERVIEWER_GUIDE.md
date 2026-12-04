# Running a 60-minute mock of an AI-assisted coding round

For a coach or practice partner. The candidate needs a laptop with the practice pack, the lab's
tools installed and an AI coding agent (Claude Code if possible). Share the screen so you can
watch the terminal and the editor.

## Before the session (5 minutes)
1. Pick one lab and two drills: one bug, then one feature. Good first pairs:
   - card-portal: BUG-01 + FEAT-01, or BUG-08 + FEAT-05 (frontend)
   - storefront-ts: BUG-03 + FEAT-01
   - payments-java: BUG-03 + FEAT-01
   - rewards-go: BUG-03 + FEAT-01
2. Read both tickets and their write-ups in `solutions/` so you know the answers.
3. Have the scorecard (`SCORECARD.md`) open. Note the start time.

## Timeline

| Time | What happens | Your role |
|---|---|---|
| 0:00 | Introductions; candidate runs `python drill.py start <lab> <BUG>` and opens TASK.md | Say: "Think out loud. You can use the AI assistant for anything." |
| 0:02 | **Task 1: the bug** (about 20 minutes) | Watch. Answer clarifying questions briefly and factually. Do not volunteer hints before minute 12. |
| 0:22 | **Discussion 1** (about 5 minutes) | Ask 2-3 questions from the bank below. |
| 0:27 | **Reset**: `python drill.py start <lab> <FEAT>` (a fresh copy, no bug) | Say: "The code has been reset. New task." |
| 0:28 | **Task 2: the feature** (about 20 minutes) | Inject one change of requirement around 0:38 (see below). |
| 0:48 | **Discussion 2** (about 5 minutes) | Questions from the bank. |
| 0:53 | Candidate runs `python drill.py check` on both workspaces | Note results; it is fine if the feature is unfinished. |
| 0:55 | Candidate's questions; you score privately | Debrief after scoring, not before. |

Stop each task at its time even if it is unfinished. Candidates report that finishing is not
required; how they work is what counts.

## Hints: use the smallest one that unblocks
1. **Question:** "What does the rule in the docs say should happen?" / "How would you reproduce it?"
2. **Direction:** "Have you looked at how <the behavior> is computed?" / "Which layer returns the wrong value?"
3. **Location:** name the file. Record every hint on the scorecard.

## Changing the requirement mid-task (tests adaptability)
Say it as new information from a stakeholder, once, around halfway through Task 2.

| Drill | What you say | What a strong response looks like |
|---|---|---|
| card-portal FEAT-01 | "Product says the limit should not count purchases that were refunded later the same day." | Asks whether partial refunds count, estimates the change (net today's purchases with refunds linked to them), decides whether it fits the time, says so. |
| card-portal FEAT-03 | "Finance: if the customer already paid at least the amount before the due date, autopay should not run." | Notes it changes the nightly job, not statement generation; proposes a check at run time; asks how 'already paid' is measured. |
| card-portal FEAT-04 | "The accountants want refunds in a separate 'credit' column instead of negative amounts." | Confirms the exact columns, updates tests first, keeps old behaviour? asks whether other consumers rely on it. |
| card-portal FEAT-06 | "Leave out utilities from the insights." | Asks: from totals and shares too? Implements as a parameter or constant, updates the tests. |
| storefront-ts FEAT-01 | "Shipped orders can't be cancelled, but orders with a shipping label printed can't either." | Asks where 'label printed' lives (it does not yet); proposes a status or flag; scopes it. |
| payments-java FEAT-01 | "Reversals over $1,000 need a supervisor; return 403 for now." | Adds a clear check and test; asks how the supervisor is identified later. |
| rewards-go FEAT-01 | "Redemptions must leave at least 100 points in the account." | Changes the balance check, adds a boundary test, mentions the error code. |
| any bug | "Ops says this also happened yesterday on a different endpoint." | Searches for the same pattern elsewhere before declaring victory. |

## Discussion question bank
- Walk me through the root cause. How did you narrow it down?
- How do you know your fix works? What would make you less sure?
- What did the assistant get wrong, or what did you not accept? Why?
- Why did the existing tests not catch this?
- What else could break because of your change? Who else calls this code?
- What would you do with another 30 minutes? What would you ship today?
- How would this behave with two requests at the same time?
- How would you roll this out safely in production (flag, migration, monitoring)?
- Which prompt worked best, and why? Which one would you write differently?

## Scoring
Score each dimension 1-4 on `SCORECARD.md` while it is fresh. Use the evidence you wrote down,
not the overall impression. A candidate who finished only the bug but drove the assistant well,
verified carefully and explained clearly can score well; one who finished both by accepting
everything the assistant wrote should not.
