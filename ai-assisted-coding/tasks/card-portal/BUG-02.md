# BUG-02: Customers can spend past their credit limit

**Type:** bug  **Time:** about 20 minutes, then 5 minutes explaining  **Area:** backend

## Report (from the credit risk team)
> Account 1182 has a $500.00 limit. A hotel placed a $400.00 hold on Friday. On Saturday we
> approved a $300.00 purchase on the same card. The account is now $200 over its limit before the
> hotel charge has even settled. The portal also shows more available credit than it should.

## What should happen
See `docs/BUSINESS_RULES.md`, "Balances and available credit".

## Done when
- Available credit is correct in the account summary.
- Authorizations use the correct available credit.
- A test reproduces the report and passes after your fix; existing tests still pass.
- You can explain why the existing tests did not catch this.
