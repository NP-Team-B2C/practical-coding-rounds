# Mock 3: AI servicing assistant (unit cost, containment and trade-offs)

**Format to rehearse:** 60 minutes, interviewer-led. Your partner holds `interviewer_notes.md`.

## Stage 1: framing (about 6 minutes)
A bank wants an LLM-based assistant in its app to handle customer servicing chats before a human
agent does. Today every contact goes to a human at **$6.00 per contact, fully loaded**.
The product team's draft says the assistant will cost far more than humans and should be stopped.
How would you decide whether to build it? What would each stakeholder worry about?

## Stage 2: read the draft (about 12 minutes)
`cost_model.py` and `data/intents.csv` (monthly contacts, containment rate, turns per chat,
input and output tokens per turn). Prices are illustrative, per **million** tokens. Without
running it: what does the draft compute, what is wrong, and roughly what should the bot cost be?

## Stage 3: unit economics (about 15 minutes)
- Bot cost per conversation for each intent, and blended cost per contact (bot plus escalations).
- The contact-weighted containment rate (and why the draft's number is wrong).
- Monthly saving against the all-human baseline and payback on the build cost (ask for it).

## Stage 4: new information (about 12 minutes)
Your partner will tell you about repeat contacts, staffing, and a regulatory requirement for one
intent. Update the model. What happens to the saving and the payback?

## Stage 5: optimise (about 10 minutes)
Engineering proposes two cost cuts: route simple intents to a smaller model, and use prompt
caching. Evaluate both. Where should the team spend its effort instead?

## Stage 6: recommendation (about 5 minutes)
One minute: build or not, how to launch, what to measure, what would make you stop.
