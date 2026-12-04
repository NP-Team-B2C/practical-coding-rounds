# Pair programming rounds

Prep guide and practice pack for coding interviews where you write code together with an engineer:
you build a small system as requirements arrive in levels, change a codebase you have never seen,
refactor legacy code, or take turns writing tests and code. The interviewer answers questions,
suggests ideas, pushes back and changes the requirements, and scores how you work with them as much
as the code. Thoughtworks, Shopify and Stripe are among the companies that describe rounds like
these publicly.

**Read the guide:** [PDF](Pair_Programming_Guide.pdf) (opens here on GitHub) or
[Word](Pair_Programming_Guide.docx) (download). The rest of this folder is its practice material:
three progressive problems and a refactoring kata with tests in Python, TypeScript, Java and Go, two
TDD katas, pairing tickets on real codebases, and a kit for a friend to play the interviewer.

> Synthetic practice material: the problems, katas and tests are written for practice and are not
> any company's interview questions. Read the prep material your recruiter sends for the official
> description of your round.

## What the guide covers

- **Part A:** the formats companies use, how pairing rounds are scored (an eight-dimension
  scorecard), the **PAIRS** method (Plan together, Advance in small steps, Invite input, Refine,
  Summarise), communicating as driver and navigator, and your setup and code habits.
- **Part B:** playbooks for progressive problems, existing codebases (bug squash and integration),
  refactoring, test-driven pairing, and managing the clock.
- **Part C:** four worked sessions with real commands, code and test output: a key-value store in
  Python (two sessions), a refactoring kata in TypeScript and a ping-pong TDD kata in Python.
- **Part D:** this practice pack, solo and partner practice, a mock-interview kit, a 14-day plan,
  cheat sheets for four languages, and sources.

## Quick start

```bash
cd pair-programming
python pair.py list                                   # problems, katas, languages
python pair.py start kv-store --lang python           # or typescript, java, go
# open ../pairing-workspaces/kv-store-python/, read SPEC.md out loud, plan, then code
python pair.py check                                  # tests for the levels revealed so far
python pair.py next                                   # reveal the next level (brief + tests)
python pair.py status                                 # minutes spent per level
python pair.py timer 60                               # optional countdown, in a second terminal
```

Without `--dir`, `check`, `next`, `status`, `reset` and `solution` use the workspace you are in, or
else the last one you started. Workspaces go in `pairing-workspaces/` at the top of the repository,
which git ignores.

**Requirements.** Python 3.9 or later for `pair.py` and the Python track. For the other tracks:
Node.js 22.18 or later (older versions fall back to `npx tsx`), JDK 17 or later, or Go 1.21 or
later. `python pair.py selftest` runs every reference solution against every level in each language
you have installed, which is a quick way to check your setup.

## The exercises

| Exercise | Type | Levels | What it practises |
|---|---|---|---|
| [`kv-store`](problems/kv-store/) | Progressive problem | 4 | State and ordering; expiry as a design change; nested transactions |
| [`rate-limiter`](problems/rate-limiter/) | Progressive problem | 4 | Time windows and boundaries, checking before counting, sliding windows, rankings |
| [`expense-splitter`](problems/expense-splitter/) | Progressive problem | 4 | Money in cents, leftover cents, greedy settlement, keeping events for undo |
| [`loyalty-points`](katas/refactoring/loyalty-points/) | Refactoring kata | 2 | Characterization tests, small safe refactorings, then a new requirement |
| [`coupon-engine`](katas/tdd/coupon-engine/) | TDD kata | - | A test list and ping-pong TDD; no starter code |
| [`meeting-rooms`](katas/tdd/meeting-rooms/) | TDD kata | - | Intervals, boundaries and choosing the best candidate, test first |
| [`existing-codebase/`](existing-codebase/) | Pairing tickets | - | Bug squash and integration tickets on the apps in `../ai-assisted-coding/` |

Every progressive problem and the refactoring kata run in Python, TypeScript, Java and Go: the
level tests are plain text (`incr 2 visits 5 -> 6` means "call `incr(2, "visits", 5)` and expect
`6`"), and a small runner per language checks your class against them.

## A session, step by step

1. `pair.py start` creates a workspace with `SPEC.md` (the brief for level 1), your starter file,
   `tests/level1.txt` and `NOTES.md` for questions, assumptions and test ideas.
2. Read the brief and the tests out loud, ask your partner the questions that change the code, say
   your plan, then build in small steps, running `python pair.py check` after each one.
3. When the level passes, summarise and run `python pair.py next`: a new section appears at the end
   of `SPEC.md` and a new test file in `tests/`. Say what changes in your design before you code it.
4. Afterwards: `python pair.py status` for the time per level, `python pair.py solution --copy` for
   the reference solution, the problem's `INTERVIEWER_NOTES.md` for common slips, and
   `templates/RETRO.md` for one habit to practise next time.

## Practising with a partner

A friend can play the interviewer without knowing the problem: [`mock_interview/`](mock_interview/)
has a 60-minute timeline, navigator prompts, a hint ladder and a scorecard, and each problem has
`INTERVIEWER_NOTES.md` with timings, good questions and discussion topics per level. Swap roles for
the next problem; playing the interviewer shows you what they notice.

## What's in this folder

| Folder or file | Contents |
|---|---|
| `Pair_Programming_Guide.pdf` / `.docx` | The guide |
| `pair.py` | Session tool: start, check, next, status, reset, solution, timer, selftest |
| `problems/` | `kv-store`, `rate-limiter`, `expense-splitter`: briefs per level, tests, starters and solutions in four languages, interviewer notes |
| `katas/` | The `loyalty-points` refactoring kata (four languages) and two TDD katas with Python reference solutions |
| `existing-codebase/` | Pairing tickets on the four apps in `../ai-assisted-coding/` |
| `mock_interview/` | Interviewer guide, scorecard, navigator prompts |
| `templates/` | Session plan, notes and retro templates |
| `harness/` | The per-language test runners that `pair.py` copies into each workspace |

The other practical rounds in this repository: [`../ai-assisted-coding/`](../ai-assisted-coding/)
and [`../coding-case/`](../coding-case/).
