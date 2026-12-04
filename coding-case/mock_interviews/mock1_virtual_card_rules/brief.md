# Mock 1: Virtual card numbers (rules, code and economics)

**Format to rehearse:** 60 minutes, interviewer-led. Business discussion first, then you trace a
business rule through code by hand, find the bugs, write a similar method, and finish with the
numbers and a recommendation. In the interview you will probably not run code; practise without
running it, then run it afterwards to check yourself.

Your practice partner or coach holds `interviewer_notes.md` and reveals information only when you
ask for it or reach that stage. Do not read it first.

## Stage 1: business discussion (about 8 minutes)
A card issuer's customers can create a virtual card number (VCN) for online shopping. The VCN is
linked to their real card, can be paused or deleted at any time, and locks to the first merchant
that uses it. Product wants to expand VCN adoption.
- Who benefits from VCNs, and who might push back? (customers, merchants, fraud operations, product, servicing)
- What could go wrong for a customer?
- What would you want to measure?

## Stage 2: trace the rules by hand (about 12 minutes)
Business rules for authorising a VCN transaction:
1. The VCN must be **active** (not paused, not deleted).
2. A VCN is valid **through the last day** of its expiry month.
3. The VCN **locks to the merchant** of its first approved transaction; later transactions at a
   different merchant are declined.
4. If the VCN has a **monthly limit**, the total approved in the calendar month **plus this amount**
   must not exceed it.
5. The amount must be positive.

Card `vcn-1`: active, expires 11/2026, monthly limit $50.00. For each transaction, say what the
**rules** require and what `virtual_card.py` **actually returns**. Write a table.

| # | Date | Merchant ID | Descriptor | Amount |
|---|---|---|---|---|
| T1 | 2026-11-03 | M100 | NETFLIX.COM | 15.49 |
| T2 | 2026-11-10 | M200 | SPOTIFY | 11.99 |
| T3 | 2026-11-20 | M100 | NETFLIX.COM | 20.00 |
| T4 | 2026-11-25 | M100 | NETFLIX.COM *ADD-ON | 5.00 |
| T5 | 2026-11-29 | M100 | NETFLIX.COM | 20.00 |
| T6 | 2027-01-05 | M100 | NETFLIX.COM | 15.49 |
| T7 | 2026-11-05 | M300 | DOORDASH | 32.10 (card `vcn-2`, **paused**, expires 12/2027, no limit) |

## Stage 3: debug (about 10 minutes)
List every place the code disagrees with the rules, why it matters to a customer or to the bank,
and the fix. Say which test cases you would add.

## Stage 4: write a similar method (about 10 minutes)
Some VCNs are flagged as **subscription** cards. Write `authorize_recurring(card, txn, history)`:
approve only if the general rules pass, the merchant ID matches the previous approved charge,
the amount is within 10% of the previous approved amount (the first charge sets the baseline),
and at least 25 days have passed since the previous approved charge. Say your edge cases.

## Stage 5: economics (about 12 minutes)
Product asks whether the VCN programme pays for itself on fraud savings. Use
`data/vcn_segments.csv` (active users, card-not-present spend per user per year, share of that
spend routed through VCNs, baseline fraud rate in basis points). Ask for anything else you need.

## Stage 6: recommendation (about 5 minutes)
Give a one-minute recommendation with the numbers that support it, the risks, and what you would
do next.
