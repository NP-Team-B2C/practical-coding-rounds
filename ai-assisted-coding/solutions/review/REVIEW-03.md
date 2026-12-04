# REVIEW-03 answer key: request changes

1. **Double counting at midnight:** moving the end to the next midnight is right, but changing `<`
   to `<=` in the repositories makes the window include 00:00:00 of the next day. A purchase posted
   exactly at midnight now appears on **both** statements (the next period starts at that same
   instant). The correct fix is the window end alone (the code already has
   `end_of_day_exclusive()`), keeping the half-open range `[start, end)`.
2. **Shared code changed for one caller:** `posted_between` and `completed_between` are named with
   `end_exclusive` and may be used elsewhere; the patch silently breaks their contract.
3. **The test change is noise:** editing a comment in an existing test is harmless, but "updated one
   test whose expectation was wrong" deserves a question: which expectation, and why was it wrong?
   Changing expectations to make tests pass is a red flag.
4. **Missing boundary test on the other side:** there should be a test that something posted at
   00:00 on the day after the closing date is *not* on the statement.

What to say: "Keep the new window end, revert the two repository changes, and add the midnight test.
With half-open ranges the end is always exclusive."
