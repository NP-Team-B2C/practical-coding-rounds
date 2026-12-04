# Prompt templates (DRIVE)

The templates from chapter 5 of the guide. Fill the brackets, keep each prompt to one step, and end
any prompt that changes code with a check to run ("...then run X and show me the summary, then stop").

A good prompt has five parts: **goal** (one outcome for this step), **context** (files, rule, what
you found), **constraints** (scope, patterns, limits), **done when** (a check that passes or fails)
and **evidence** (what to show you, then stop).

## Discover (no edits)

```text
ORIENT        Summarise this repository's layout and how to run the back-end and
              front-end tests. Read the READMEs only. Don't change anything.

TRACE         Trace <the request / the screen> from <entry point> to the database.
              List the files and functions involved, in order, one line each on what
              they do. No edits.

EXPLAIN       Explain what <function> in <file> does with <specific input>. What would
              it return for <case from the ticket>? No edits.
```

## Reproduce (bugs) or Restate (features)

```text
REPRODUCE     Write a failing test in <test file> that shows <symptom>: given <setup>,
              expect <correct behaviour> (from <doc/ticket>). Follow the style of the
              existing tests. Run only that test and show me the failure. Don't change
              application code.

HYPOTHESES    Here is the failing output: <paste>. List the three most likely causes,
              with the file and line for each and how to confirm it. Don't fix anything.

PLAN          Read TASK.md. Propose a plan in 2-3 small steps, each with the files it
              touches and the tests it adds. Follow the existing patterns for
              <similar feature>. Plan only.
```

## Instruct (one step at a time)

```text
FIX           The cause is <your diagnosis> in <file>. Make the smallest change that
              fixes it. Don't edit existing tests. Run <the test> and the whole suite
              and show the summary.

SLICE         Step 1 only: <what>. Validation: <rules>. Add tests for <cases>. Run them
              and the whole suite, then stop.
```

## Verify

```text
REVIEW        Show me the diff of everything you changed and explain each hunk in one
              line. Did you change anything that is not needed for <goal>?

EDGE CASES    What inputs could still break this? Add tests for <boundary>, <empty>,
              <retry>, <time zone> if they are not covered, and run them.

SIBLINGS      Is there any other place with the same pattern as this bug? Search and list
              them; don't change them.
```

## Explain

```text
EXPLAIN DIFF  In three sentences: what was wrong, what you changed, and how the tests
              prove it.
```

## Steering

- Type a short correction and press Enter while the agent works: it reads it after its current step.
- `Esc` to stop, then: "Stop. That changes <X>, which is out of scope. Revert it and only change <Y>."
- In Manual mode, choose "No" at a permission prompt and say what to do instead.
- After two failed corrections: `/clear`, then one better prompt that includes what you learned.
- Ask neutral questions ("Which datetimes does the window cover?"), not leading ones ("The bug is
  in dates.py, right?"): agents tend to agree with the premise.
