# Five-minute explanation

Give a two-sentence summary as soon as the task ends, then walk through the structure below.
Keep each part short; the timings fit in under five minutes and leave room for questions.

## Bug
1. **Symptom** (15 s): what users saw, in one sentence.
2. **How I found it** (45 s): how I reproduced it and narrowed it down (layer, file, line).
3. **Root cause** (45 s): why the code did that; why existing tests missed it.
4. **Fix** (45 s): the change, where it is, and why it is the smallest correct one.
5. **Evidence** (45 s): the failing test that now passes, the full suite, anything I ran by hand.
6. **Risks and next steps** (60 s): other places with the same pattern, data already affected,
   concurrency, monitoring, what I would do with more time.

## Feature
1. **What was asked** (15 s), in user terms.
2. **Design, and the alternative I rejected** (60 s): where it lives and why; the pattern I
   followed; data and API changes.
3. **How it is built** (45 s): the slices, in order.
4. **Evidence** (45 s): tests per acceptance criterion, boundaries, the full suite.
5. **Done and not done** (30 s): what works now and exactly what is left.
6. **Risks, rollout, next steps** (60 s): migration, feature flag, concurrency, monitoring.

## Be ready for
- "What did the agent get wrong, or what did you not accept?" (one specific moment, and why)
- "Why didn't the existing tests catch it?" / "How do you know it works?"
- "What else could break?" / "How would you ship this safely?"
- "What about two requests at the same time?" / "What about data the bug already wrote?"
