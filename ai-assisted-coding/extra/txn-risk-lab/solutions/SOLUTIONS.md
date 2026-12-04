# Solutions and debrief notes (open only after you have tried a drill)

`reference_txn-risk-service/` contains every fix and feature below, with 26 passing tests
(`python -m pytest -q` inside that folder). Use it to compare, not to copy.

## BUG-101: cold start declined
- Root cause: `features.amount_zscore` returns `MAX_Z` (6.0) when there is no history, so a new
  account's first purchase adds 0.9 x 6 = 5.4 to the logit and lands near p = 0.88 (decline).
- Fix: return 0.0 when there are fewer than `MIN_HISTORY` prior transactions (the docstring and the
  `is_new_account` feature already say this is the design).
- Parity point to say out loud: training data computed this feature for new accounts too. If the
  training pipeline used the same buggy function, the model learned on the same distortion; if it
  used a different implementation, there is training-serving skew. Either way the fix needs a
  check of feature distributions and, ideally, a backtest before release.
- Test: add a case with 0 and with 2 prior transactions; keep the "capped at MAX_Z" test.

## BUG-102: decisions shared across customers
- Root cause: the idempotency cache key is `(merchant_id, amount)`. Two customers paying the same
  merchant the same amount get the first customer's decision, including the wrong account and txn_id.
- Fix: key on the authorisation identity, `(account_id, txn_id)`.
- What else is wrong (good discussion material): the cache is unbounded (memory grows forever) and
  has no time limit; it is per process, so retries that land on another replica are not idempotent;
  a cached decision could be returned after a rule or threshold change. Production answer: a shared
  store (for example Redis) with a TTL that matches the network retry window, keyed by an
  idempotency key from the caller. The reference adds an LRU bound of 10,000 entries.
- Severity: this is a data-exposure bug (one customer's decision data in another's response), so it
  is a stop-the-line issue, not a cosmetic one.

## BUG-103: velocity off by one
- Root cause: `txn_count_10m` counts prior transactions only, but the rule compares it with
  `velocity_max` as if it included the current one. The 5th transaction has 4 prior, so it passes.
- Fix: `feats["txn_count_10m"] + 1 >= rules_cfg["velocity_max"]`. Alternative: change the feature to
  include the current transaction, but that changes a model input and needs retraining. Fixing the
  rule is the smaller, safer change; say why.

## FEAT-201: per-category thresholds (see `scoring.thresholds_for`)
Copy the global thresholds, apply the category's overrides, validate 0 <= review <= decline <= 1,
never mutate config. Tests: override, fallback for unknown category, invalid override rejected,
config unchanged after use.

## FEAT-202: reason codes (see `scoring.top_reasons`)
Contribution = weight x feature value. Keep only positive contributions, sort by contribution
descending then by name (deterministic), take 3, map to readable codes. Discussion: for a linear
model this is exact; for a tree model you would use SHAP values; for adverse-action notices the
codes need compliance review, so keep the mapping in versioned config.

## FEAT-203: batch endpoint (see `api._score_batch`)
Validate the envelope (400), cap the size (413), parse each item separately (per-item error with
its index), score valid items in timestamp order, return results in the caller's order. Discuss:
partial-failure semantics, why ordering matters for velocity, idempotency per item, and a time
budget for the whole batch.

## FEAT-204: PSI (see `monitoring.population_stability_index`)
PSI = sum over bins of (actual - expected) x ln(actual / expected), shares floored at a small eps
so empty bins do not give log(0). Common reading: below 0.1 stable, 0.1 to 0.2 moderate shift,
above 0.2 investigate. Discuss: PSI on inputs (data drift) is not the same as performance drift;
fraud labels arrive late (chargebacks take weeks), so pair input drift with proxy metrics such as
decline rate and review-queue hit rate.

## PERF-301: latency
Profile first (`python -m cProfile -s cumtime bench.py`). Three costs dominate on the 20,000-transaction
account: `statistics.pstdev` over every amount (it uses exact rational arithmetic, so it is the single
biggest cost), sorting the full history on every call, and copying and filtering it.
The reference keeps history sorted on insert (append in the common case, insert for late events),
answers "before" and "window" questions with binary search, and keeps prefix sums of amount and
amount squared so mean and standard deviation are O(1). Result on the benchmark: about 5 ms to about
0.01 ms per decision. Proof of no behaviour change: `test_fast_path_matches_slow_path` compares the
fast path with the original full-history path on random data with out-of-order arrivals.
Trade-offs to mention: prefix sums of squares can lose precision for very large values (use Welford
or Decimal if amounts are huge), late events cost O(n), and memory grows with history (cap history
or move aggregates to the feature store).

## REVIEW-401: what a strong review says about `ai_patch_feat201.diff`
1. **Mutates shared config.** `cfg["thresholds"].update(overrides)` permanently changes the global
   thresholds. After one gift-card transaction every later transaction uses decline = 0.55. This is a
   production incident waiting to happen and makes behaviour depend on request order.
2. **Weakens an existing test to make it pass.** The gift-card test now accepts any action, so it can
   never fail. Changing an assertion without a stated reason is a red flag in AI output.
3. **Test that tests nothing.** `test_travel_threshold` asserts only that a decision exists.
4. **Hard-coded duplicate of config.** The `travel` branch repeats the config value in code; the two
   will drift apart.
5. **Swallows all errors.** `except Exception: pass` hides config mistakes; an invalid override should
   fail loudly at load time.
6. **Logs customer data to stdout.** The `print` writes account ID and amount on every request: a data
   handling problem at a bank and noise in production logs. Use structured logging without sensitive
   fields, at debug level.
7. **No validation** that review <= decline.
8. **Decision:** request changes. Ask for a pure `thresholds_for(category, cfg)` function, validation at
   config load, real tests (override, fallback, invalid), and restoration of the original assertion.
