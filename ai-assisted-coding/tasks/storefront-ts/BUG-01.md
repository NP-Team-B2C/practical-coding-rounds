# BUG-01: Coupons are discounting shipping

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from finance)
> Small orders with WELCOME10 get a bigger discount than they should. A customer bought one $24.00
> tee with WELCOME10 and got $3.00 off. 10% of $24.00 is $2.40. Large orders look fine.

## What should happen
See `docs/RULES.md`, "Pricing": coupons never discount shipping or tax.

## Done when
- Percent coupons take their percentage of the merchandise only; tax and totals follow.
- Category and fixed coupons are unchanged.
- A regression test covers the report; existing tests still pass.
- You can explain why large orders looked fine.
