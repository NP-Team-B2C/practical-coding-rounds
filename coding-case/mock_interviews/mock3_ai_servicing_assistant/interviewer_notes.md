# Mock 3 interviewer notes (coach or practice partner only)

## Stage 1
Drivers: contacts, containment (true resolution), bot unit cost, human cost actually released,
build and run cost. Stakeholders: contact-centre operations (staffing, quality), Risk and
Compliance (wrong answers, disclosures, complaints, model risk validation), customers (speed,
frustration, easy route to a human), Finance (payback), Engineering (latency, reliability).

## Stage 2: bugs
1. Prices are per million tokens but the code divides by 1,000: bot cost is 1,000 times too high
   (the draft shows $54.6M a month for the bot, which should fail a sanity check: 2.4M chats at a few
   cents each is tens of thousands of dollars).
2. Bot cost is charged only on contained chats; every chat starts with the bot, so escalated chats
   cost bot plus human.
3. Human cost multiplies escalations by (1 - containment) a second time.
4. Containment is a simple mean of rates (72.0%) instead of contact-weighted (81.7%).

## Stage 3 answers (large model)
Bot cost per conversation: balance $0.0215, due date $0.0202, lock/unlock $0.0328, rewards $0.0625,
fraud follow-up $0.0775, disputes $0.1000. Blended cost per contact ranges from $0.50 (balance) to
$3.70 (disputes). Break-even containment is below 2% for every intent: token cost is not the issue.
Reveal on request: build cost **$18.0M**; run cost **$900K a month** (team, monitoring, evaluation).
Contact-weighted containment 81.69%; human cost $2.64M a month; saving **$10.77M a month**;
payback **1.67 months**. Strong candidates distrust this number and ask what "contained" means.

## Stage 4 reveals
- 15% of "contained" chats come back to a human within 7 days (containment is not resolution).
- Only 60% of human cost is avoidable in year one (staffing is partly fixed).
- Disputes: after authentication and intake (2 turns), a human must handle them.
Answers: with repeats and fixed staffing, saving **$5.01M a month**, payback **3.59 months**; with
disputes to humans, effective containment 66.60%, saving **$4.78M a month**, payback **3.77 months**.

## Stage 5 reveals and answers
Small model on balance, due date and lock/unlock: cheaper tokens but resolves 2 points fewer chats.
Prompt caching: 70% of input tokens are a static prefix billed at 10% of input price when cached.
- Small-model routing **lowers** the saving by about $79K a month (lost containment outweighs tokens).
- Caching raises it by about $26K a month.
- One point of containment across all intents is worth about **$73K a month**.
Strong answer: spend effort on resolution quality (evaluation sets per intent, retrieval of account
data, clean handoff to humans, repeat-contact tracking), not on token cost; use caching because it is
nearly free; test smaller models only with containment measured.

## Stage 6
Build, launch on the high-volume simple intents first with a human always one tap away, measure
resolution (not deflection), repeat contacts, complaints and CSAT, and keep disputes human after
intake. Stop or roll back if repeat contacts or complaints exceed agreed thresholds.

## Rubric (1 to 4 each)
Sanity-checks numbers; finds the four bugs; weighted average; adapts to reveals; optimisation judged
by business value, not cost alone; stakeholder and risk view; clear recommendation with thresholds.
