# Mock interviews

Four unseen, interviewer-led coding cases that are not in the guide. Run them with a partner
as timed 60-minute dress rehearsals, ideally after working through the guide.

| Mock | Business question | Skills |
|---|---|---|
| [1 Virtual card rules](mock1_virtual_card_rules/) | Do virtual card numbers pay for themselves? | Trace a rule by hand, debug, write a similar method, weighted fraud rate, payback |
| [2 Cash-back redesign](mock2_cashback_redesign/) | Move the portfolio to 3/2/1 category rewards? | Messy data, weighted averages, break-even spend lift, profit-neutral rate |
| [3 AI servicing assistant](mock3_ai_servicing_assistant/) | Build an LLM servicing assistant? | Token unit cost, weighted containment, payback, optimisation vs business value |
| [4 Fraud threshold economics](mock4_fraud_threshold_economics/) | Which threshold and which model? | Cost-weighted threshold, capacity constraint, serving cost, latency |

Each folder has:

- `brief.md`: the candidate's view of the case.
- `interviewer_notes.md`: for the partner only. What to reveal and when, the answers, and a rubric.
- Starter code with planted bugs, and the case data in `data/`.
- `solution/solution.py`: prints every number in the interviewer notes.

## How to run a mock

1. The candidate gets only `brief.md` and the starter code. Don't open `interviewer_notes.md` or
   `solution/` before the mock.
2. The partner reads `interviewer_notes.md` and runs a 60-minute mock, revealing information only when
   asked or at the stage marked.
3. Debrief with the rubric at the end of the notes, then run the solution together:

```bash
cd mock1_virtual_card_rules
python solution/solution.py
```

Python 3.9 or later, standard library only. numpy is needed only to regenerate the mock 4 data
(`mock4_fraud_threshold_economics/data/make_data.py`), and that CSV is already included.
