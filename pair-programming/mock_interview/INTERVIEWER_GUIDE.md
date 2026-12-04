# Running a pair programming mock

For the friend, colleague or coach who plays the interviewer. You do not need to know the problem
in advance: read the problem's `INTERVIEWER_NOTES.md` and its reference solution for ten minutes
before you start.

## Before the session

1. Pick a problem the candidate has not seen: `kv-store`, `rate-limiter` or `expense-splitter`
   (60 minutes), or the `loyalty-points` refactoring kata (45 minutes).
2. The candidate runs `python pair.py start PROBLEM --lang LANG` and shares their screen. They read
   only `SPEC.md` and the tests in their workspace.
3. Keep open: the problem's `INTERVIEWER_NOTES.md`, `NAVIGATOR_PROMPTS.md` (this folder) and the
   scorecard (`SCORECARD.md`).

## Your role

You are the candidate's pair, not an examiner behind glass. Answer questions about the
requirements, react to their ideas, and occasionally suggest something, the way a colleague would.
You also play the product owner: you decide the answers to anything the brief leaves open.

- Do not volunteer requirements; answer when asked.
- Let them drive. Take over the keyboard only if the format you are practising is ping-pong TDD.
- Use the hint ladder below before you give an answer away, and note every hint on the scorecard.

## A 60-minute timeline

| Minute | What happens |
|---|---|
| 0-3 | Introductions. "We'll build something together. Think out loud, ask me anything, and treat me like a teammate." |
| 3-8 | The candidate reads level 1 out loud, asks questions and proposes a plan. |
| 8-20 | Level 1. Use one or two navigator prompts. When the tests pass, they run `python pair.py next`. |
| about 20 | If level 1 is not done by minute 22, agree to move on: "Let's park that and look at the next part." (`pair.py next --force`) |
| 20-45 | Levels 2 and 3. Watch how they change the design. |
| 45-52 | Level 4 if there are at least ten minutes left, otherwise discuss how they would build it. |
| 52-55 | "If you had another hour, what would you do next?" Then their summary. |
| 55-65 | Debrief: score each dimension, name two strengths and the two most useful changes. |

## The hint ladder

Climb one rung at a time, and wait at least a minute between rungs.

1. **A question:** "What happens to the count when a key expires?"
2. **Where to look:** "I think the problem is in how `count` decides which keys exist."
3. **An approach:** "What if every read went through one helper that checks expiry?"
4. **The answer:** say it, let them type it, and note it. Then move on.

## The debrief

- Ask first: "How do you think it went? What would you do differently?"
- Go through the scorecard together. Quote moments ("at minute 12 you started coding before we
  agreed what `scan` returns").
- Compare their design with the reference solution in `solution/LANG/` and the notes. A different
  design is fine if they can explain why it fits.
