# Pairing on an existing codebase

Some pairing rounds do not start from a blank file. You get an unfamiliar service and a ticket:
find and fix a bug (often called a bug squash or bug bash), or add a small feature that calls an
existing API (an integration round). Stripe is the best-known example of both formats.

You don't need new material for this. The four apps in
[`../../ai-assisted-coding/`](../../ai-assisted-coding/) (a FastAPI and React card portal, a
TypeScript storefront, a Java payments service and a Go rewards service) come with tickets, a
reset tool and hidden acceptance checks. Practise them as a pair, without an AI assistant (unless
your interview allows one).

## How to run a session

```bash
cd ai-assisted-coding
python drill.py start rewards-go BUG-02          # creates ../agentic-drills/rewards-go-BUG-02
# work in that folder as a pair: one person drives, the other navigates; swap halfway
python drill.py check --dir ../agentic-drills/rewards-go-BUG-02
```

Read the lab's README for its setup (each lab lists what to install). `drill.py check` runs the
app's own tests and the hidden acceptance checks for the ticket.

## Tickets that work well for pairing

| Format | Ticket | App and language | Time |
|---|---|---|---|
| Bug squash | `rewards-go BUG-02`: expired points can be used on the expiry date | Go | 25 min |
| Bug squash | `storefront-ts BUG-04`: changing a quantity in the cart adds to it | TypeScript | 20 min |
| Bug squash | `payments-java BUG-01`: customers cannot send their whole balance | Java | 20 min |
| Bug squash | `card-portal BUG-05`: frozen cards still approve purchases | Python | 20 min |
| Bug squash | `card-portal BUG-03`: purchases on the closing date land on the next statement | Python | 30 min |
| Feature | `storefront-ts FEAT-01`: cancel an order within 30 minutes | TypeScript | 35 min |
| Feature | `payments-java FEAT-01`: reverse a transfer within 24 hours | Java | 40 min |
| Feature | `rewards-go FEAT-01`: redeem points for a statement credit | Go | 35 min |
| Feature | `card-portal FEAT-02`: block merchant categories per card | Python | 40 min |

## What to practise

1. **Orient out loud** before you change anything: read the README, find the entry point, run the
   tests, say what you think each folder does. Your partner should be able to follow your map.
2. **Reproduce first.** For a bug, write or find a failing test (or a request) before fixing it.
3. **Make the smallest change** that fixes the ticket, then look for the same mistake elsewhere.
4. **Explain the diff** at the end, as you would in a code review: what changed, why, what you
   tested, what you would check in production.

The guide's Chapter 7 covers this format in detail.
