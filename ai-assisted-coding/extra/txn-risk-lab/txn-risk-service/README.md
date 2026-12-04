# txn-risk-service

A small card-transaction fraud scoring service. It is deliberately realistic: several modules,
a config file, a test suite, an HTTP API, some planted bugs and some unfinished features.
Use it to rehearse an AI-assisted coding round: an unfamiliar codebase, an AI coding
assistant (Claude Code), and an interviewer watching how you direct and check the assistant.

## Layout

| Path | What it does |
|---|---|
| `riskservice/models.py` | `Transaction` and `Decision` dataclasses |
| `riskservice/store.py` | In-memory per-account transaction history |
| `riskservice/features.py` | Point-in-time features (amount z-score, velocity, merchant risk, ...) |
| `riskservice/rules.py` | Hard decline rules (blocked category, velocity, geo jump) |
| `riskservice/scoring.py` | Logistic model, decision thresholds, reason codes |
| `riskservice/service.py` | `RiskService.score_transaction`: orchestration, idempotency cache, audit log |
| `riskservice/monitoring.py` | Drift helpers (PSI is not implemented yet) |
| `riskservice/api.py` | Standard-library JSON API: `POST /score`, `GET /health` |
| `config/model.json` | Model weights, thresholds, rule settings, drift baseline |
| `tests/` | pytest suite (some tests fail on purpose: they describe the bugs) |
| `bench.py` | Latency benchmark used by PERF-301 |
| `reviews/ai_patch_feat201.diff` | An AI-generated patch to review (REVIEW-401) |

## Run

```bash
python -m pip install pytest      # the only dependency
python -m pytest -q               # expect 4 failures before you fix anything
python bench.py                   # baseline latency
python -m riskservice.api         # optional: serve on http://127.0.0.1:8080
```

Python 3.9 or later. No other packages are needed.

## How to practise

Open `TASKS.md`. Each card is one timed drill. Reset the repo between drills
(`git init && git add -A && git commit -m base` once, then `git stash -u` or `git checkout .`
to reset), exactly as the real round resets the code between the bug part and the feature part.

Do not open `../solutions/` until you have finished a drill and written your own notes.
