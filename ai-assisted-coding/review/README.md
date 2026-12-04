# Review drills: judge the assistant's patch

In the interview you must read every change the assistant makes and decide whether to keep it.
These drills train exactly that. Each file shows what the candidate asked for, what the assistant
said, and the patch it produced. The patches are realistic: they look reasonable and some of the
existing tests even pass.

How to practise (10 minutes each):
1. Read the ticket in `tasks/card-portal/` that the patch is for.
2. Read the patch line by line. Write review comments as you would on a pull request: what is
   wrong, why it matters, and what you would ask for instead.
3. Decide: approve, or request changes. Say it out loud as you would to the interviewer.
4. Compare with the answer key in `solutions/review/`.

You can also check a suspicion: start the matching drill, apply the patch by hand, and run the
acceptance check (`python drill.py check`).
