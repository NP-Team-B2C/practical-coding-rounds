# REVIEW-01 answer key: request changes

1. **It ignores the idempotency key.** The rule is "same key, same refund". The patch treats two
   refunds of the same amount on one purchase as a retry, so a legitimate second $10 partial refund
   (new key) is silently swallowed and the customer is never credited.
2. **It removes a business rule.** Reusing a key for a different purchase used to be a 409
   (`idempotency_key_reused`). Now it is allowed and creates a refund.
3. **The claim "all tests pass" proves little:** no test covered retries before, and the patch adds
   none. Ask for a failing test first.
4. **Style and layering:** a raw query in the service instead of the repository function that
   already exists for this lookup.
5. **The real cause is one line:** the existing lookup filters on `status="pending"`, but refunds are
   created as `posted`. Remove the filter; keep the 409 branch.

What to say: "This changes what counts as a duplicate, which is a product rule, and it drops the
key-reuse check. I'd like the minimal fix to the lookup plus a test that retries with the same key,
a test with two different keys and equal amounts, and the key-reuse test."
