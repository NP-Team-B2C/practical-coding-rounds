# Expense splitter

Shared expenses in cents: equal splits and balances, weighted shares and payments, settling up, then undo and history.

Four levels, revealed one at a time the way an interviewer adds requirements. Start it with:

```bash
cd pair-programming
python pair.py start expense-splitter --lang python      # or typescript, java, go
```

This creates a workspace (by default `pairing-workspaces/expense-splitter-<lang>/` at the top of the
repository) with the brief for level 1 (`SPEC.md`), your starter file and the level 1 tests. Run
`python pair.py check` for the tests and `python pair.py next` for the next level.

> **Don't read ahead.** `levels/` and `tests/` hold every level, and `solution/` and
> `INTERVIEWER_NOTES.md` are for after the session or for the partner playing the interviewer.
> Practise the way the interview works: one level at a time.

| Folder or file | What it is |
|---|---|
| `levels/` | The brief, one file per level (`pair.py` copies them into `SPEC.md` as you go) |
| `tests/` | Language-neutral tests, one file per level: one call per line, `op args -> expected` |
| `api.txt` | Argument types for each operation, used by the test runners |
| `starter/` | Level 1 starter files: `expense_splitter.py`, `expenseSplitter.ts`, `ExpenseSplitter.java`, `expensesplitter.go` |
| `solution/` | Reference solutions for all four levels in all four languages |
| `INTERVIEWER_NOTES.md` | Timing, good questions, common slips and discussion questions for each level |
