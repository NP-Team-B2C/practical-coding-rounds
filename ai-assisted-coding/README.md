# AI-assisted coding rounds

Prep guide and practice pack for coding interviews where you are expected to use an AI coding
assistant or agent: you work in a realistic codebase (or build something) with the AI while an
engineer watches how you direct it, check its work and explain your thinking. Companies run these
rounds in different ways: an agent such as Claude Code in the terminal of an online IDE (for
example Capital One's agentic round on CodeSignal), an assistant built into the interview editor
(Meta's AI-enabled round on CoderPad), or your own AI tools on your own machine (Canva).

**Read the guide:** [PDF](AI_Assisted_Coding_Guide.pdf) (opens here on GitHub) or
[Word](AI_Assisted_Coding_Guide.docx) (download). The rest of this folder is its practice material:
four apps with 31 timed drills, a tool that resets the code and checks your work, reference
write-ups, patch-review drills and a mock-interview kit.

> Synthetic practice material: the apps, bugs and tickets are written for practice and are not any
> company's code, data or interview questions. Read the prep material your recruiter sends for the
> official description of your round.

## What the guide covers

- **Part A:** the formats companies use, how these rounds are likely judged (an eight-dimension
  scorecard), the **DRIVE** method (Discover, Reproduce or Restate, Instruct, Verify, Explain),
  running an AI coding agent under time pressure (shown with Claude Code), prompting, and
  reviewing AI changes.
- **Part B:** playbooks for finding your way in a large codebase, fixing bugs, building features,
  thinking aloud and the five-minute discussion, and managing 60 minutes.
- **Part C:** five worked sessions on the `card-portal` app, prompt by prompt, with real terminal
  output, diffs and test results, including one where the agent's fix passes every test and is
  still wrong.
- **Part D:** this practice pack, solo practice and mock interviews, a 14-day plan, how to build
  your own drills, cheat sheets, glossary and sources.

## Quick start

```bash
cd ai-assisted-coding
python drill.py list                                    # labs and drills
python drill.py start card-portal BUG-01                # creates ../agentic-drills/card-portal-BUG-01
python drill.py timer 20                                # optional countdown, in a second terminal

# in the new workspace (open it in your editor too)
cd ../agentic-drills/card-portal-BUG-01
claude                                                  # or your own agent; read TASK.md, then work out loud

# back in ai-assisted-coding/ when time is up
python drill.py check --dir ../agentic-drills/card-portal-BUG-01
```

Without `--dir`, `check` and `reset` use the workspace you are in, or else the last drill you
started. For `card-portal`, activate the Python virtual environment (see the table below) in every
terminal you use, including the one where you start the agent, so that the agent can run the tests.

Then explain your work out loud in five minutes (`templates/EXPLAIN.md`), read the write-up in
`solutions/<lab>/<TASK>.md`, and log the drill (`templates/DRILL_LOG.md`).

**Why a separate workspace?** Your AI agent can read the files in the folder it runs in. Each drill
gets its own folder outside this one (by default `agentic-drills/` at the top of this repository,
which git ignores) so that the agent does not find the answers in `drills/` or `solutions/`. Start
the agent only inside the drill workspace. To keep drills completely outside your clone, pass
`--dir`, for example `python drill.py start card-portal BUG-01 --dir ~/agentic-drills/card-portal-BUG-01`.

## The labs

| Lab | Stack | Drills | Setup (once) |
|---|---|---|---|
| `card-portal` | Python FastAPI + SQLAlchemy back end, React + TypeScript + Vite front end | 8 bugs, 6 features | Python 3.10+: `python -m venv .venv`, activate it, `pip install -r labs/card-portal/backend/requirements.txt`, then run `drill.py` with that Python. Node 20.19+ or 22.12+ for front-end drills (`npm install` runs automatically). |
| `storefront-ts` | TypeScript, Node, Express 5 | 4 bugs, 3 features | Node 20.19+ or 22.12+ (`npm install` runs automatically) |
| `payments-java` | Java 17, Spring Boot 3, Maven | 3 bugs, 2 features | JDK 17+. The Maven wrapper downloads Maven on first use. |
| `rewards-go` | Go 1.22+, standard library | 3 bugs, 2 features | Go 1.22+ |
| `extra/txn-risk-lab` | Python service (fraud scoring) | bug, feature, performance and review cards | `pip install pytest`; see its README |

Pick the language you will use in the interview for most drills, and do at least a few
`card-portal` drills: a large full-stack codebase with several READMEs is the closest match to the
most detailed public reports of these rounds. Part C of the guide works through card-portal
BUG-01, BUG-08, FEAT-01, FEAT-03 and BUG-03 (with REVIEW-03), so try a few other drills first and
meet some of them completely fresh.

The same apps work for practising other rounds: without the agent, with a partner as navigator,
they make good pair programming material (see [`../pair-programming/`](../pair-programming/)).

## What else is here

| File or folder | What it is |
|---|---|
| [`AI_Assisted_Coding_Guide.pdf`](AI_Assisted_Coding_Guide.pdf) | The full guide (103 pages), for reading directly on GitHub |
| [`AI_Assisted_Coding_Guide.docx`](AI_Assisted_Coding_Guide.docx) | The same guide in Word. When Word asks to update fields on open, click Yes to refresh the contents page numbers. |
| `drill.py` | The drill tool: `list`, `start`, `check`, `reset`, `solution`, `timer`. Python 3.9+, no packages. |
| [`tasks/`](tasks/) | The ticket for each drill (copied into the workspace as `TASK.md`) |
| [`solutions/`](solutions/) | Spoilers: root cause, prompts that work, the diff, a regression test, a five-minute explanation and follow-up questions for every drill |
| [`review/`](review/) | Patch-review drills: judge a realistic but flawed AI-generated patch (answers in `solutions/review/`) |
| [`mock_interview/`](mock_interview/) | A script for a partner to run a 60-minute mock, with requirement changes to throw in, and a scorecard |
| [`templates/`](templates/) | Prompt templates, a review checklist, the five-minute explanation and a drill log |
| `drills/` | Encoded drill data (bug variants, hidden checks, reference code). Don't open it. |
| [`labs/`](labs/) | The clean apps. Read them, but run drills in a workspace. |

## How a drill works

`start` copies a lab into a new folder, plants one bug (bug drills) or leaves the app clean
(feature drills), adds `TASK.md` and makes a fresh git repository with one commit, so `git diff`
always shows exactly what you and the agent changed. `check` copies the hidden acceptance tests
in and runs the lab's test suite: everything must pass. `reset` starts the same drill again from
scratch, like the reset between the two tasks of a bug-and-feature round. `solution --apply`
writes the reference code into your workspace so you can compare it with `git diff`.

The existing tests in each lab pass in every bug drill, as in a real codebase: the bug is the gap
the tests missed, and your first job is to reproduce it.
