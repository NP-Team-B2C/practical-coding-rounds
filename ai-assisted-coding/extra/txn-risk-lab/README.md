# Extra lab: txn-risk-service (card fraud scoring, Python)

This lab comes from an earlier practice kit. It works differently from the labs in
`labs/`: every planted bug is present at once (4 tests fail on purpose), and the task cards live in
`txn-risk-service/TASKS.md`. It adds two kinds of practice the other labs do not have:

- **PERF-301**: profile and speed up a slow path without changing any result.
- **REVIEW-401**: review an AI-generated patch (`txn-risk-service/reviews/ai_patch_feat201.diff`)
  as you would a pull request, and decide whether to approve it.

## Use it

```bash
cd txn-risk-service
python -m pip install pytest
git init -q && git add -A && git commit -qm base     # once, so you can reset between drills
python -m pytest -q                                  # expect 4 failures before you fix anything
git stash -u        # or: git checkout . && git clean -fd   to reset between drills
```

`solutions/` holds a reference implementation (26 passing tests) and debrief notes. Open it only
after a drill.
