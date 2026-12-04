# Reviewing the agent's diff

Read every hunk before you accept it. Read in this order: the file list (`git diff --stat` or
`/diff`), then any change under `tests/`, then each hunk of application code, then what is missing.
Ask "why" for any line you would not have written.

## The ten questions (chapter 6 of the guide)

1. Does the change fix the **root cause** we identified, at the right layer?
2. Is it the **smallest** change that does so? Anything unrelated?
3. Were **existing tests** changed, deleted or weakened? Why?
4. Does a **new test** fail without the fix and pass with it?
5. Does it follow the **business rule** in the docs exactly, including boundaries?
6. Does it follow the codebase's **patterns** (errors, naming, layering, money and time handling)?
7. What **else calls** the changed code, and is it still correct?
8. Are there **sibling cases** with the same bug (other endpoints, other entity types)?
9. Did the agent add **error handling** that hides failures, or a new dependency?
10. Did I **see the evidence** (test output, API response), not just a claim?

## Detailed checklist

**Scope**
- [ ] Only files that the task needs changed; no drive-by refactors or reformatting
- [ ] No edited or deleted tests unless the requirement changed (and you know why)
- [ ] No debug prints, commented-out code, or new dependencies

**Correctness**
- [ ] Fixes the root cause, not the symptom; matches the written rule exactly
- [ ] Boundaries: <= vs <, inclusive dates, empty lists, zero, negative, None/null
- [ ] Money in integer cents or decimal types, with the specified rounding
- [ ] Dates and times: the right clock and time zone (often UTC) and half-open ranges
- [ ] Errors: the specified status codes and error codes; nothing swallowed
- [ ] Every caller of a changed function still works

**Fit**
- [ ] Follows the codebase's existing patterns and layering (route / service / repository)
- [ ] Frontend and backend contracts still match (field names, query parameters, types)

**Evidence**
- [ ] A test that failed before and passes now (try the revert test: stash the fix, see it fail)
- [ ] Whole suite, type check and lint run, with the output shown (not just claimed)
