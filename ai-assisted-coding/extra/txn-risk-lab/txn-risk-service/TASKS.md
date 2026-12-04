# Task cards

Timing mirrors the reported round: about 20 minutes per task, then about 5 minutes explaining
your work out loud (record yourself, or explain to your coach). Use Claude Code (or the AI
assistant you will have) for as much of the typing as you like. You are scored on how you
direct it, how you check its output, and how clearly you explain decisions, not on keystrokes.

Before every task, spend the first 2 to 3 minutes yourself: read the card, open the files it
names, run the tests, and say what you expect to find. Then brief the assistant.

---

## Part A: bug fixes (one card per 20-minute drill)

### BUG-101: New customers are declined on their first purchase
Ops report: "A brand-new cardholder (no history) was declined for a $60 restaurant bill."
Expected: cold-start accounts (fewer than 5 prior transactions) get a neutral amount signal;
the `is_new_account` feature carries the cold-start risk.
Done when: `tests/test_features.py::test_cold_start_zscore_is_neutral` and
`tests/test_service.py::test_new_customer_first_purchase_approved` pass, no other test breaks,
and you can explain why the old behaviour also hurt training-serving parity.

### BUG-102: A decision came back with someone else's account ID
Ops report: "Customer X2 bought a $4.50 coffee and the response carried account X1 and X1's txn_id."
Expected: retries of the same authorisation return the same decision (idempotency); different
authorisations never share a decision.
Done when: `tests/test_service.py::test_different_accounts_same_merchant_amount_not_shared`
passes and `test_idempotent_retry_same_decision` still passes. Be ready to discuss what else
is wrong with this cache in a long-running process.

### BUG-103: Velocity rule misses the fifth transaction
Fraud strategy report: "A card did 5 purchases in 10 minutes and the 5th was approved. The
policy says decline the 5th and later."
Done when: `tests/test_rules.py::test_velocity_fires_on_fifth_transaction` passes and
`test_velocity_quiet_on_fourth_transaction` still passes.

---

## Part B: features (one card per 20-minute drill; reset the code first)

### FEAT-201: Per-category decision thresholds
Fraud strategy wants different thresholds for some merchant categories, for example
travel `decline = 0.85` (fewer false declines on trips) and gift cards `review = 0.20,
decline = 0.55`. Add `category_thresholds` to config. Unknown categories use the global
thresholds. Invalid overrides (review above decline, values outside 0 to 1) must be rejected.
Add tests.

### FEAT-202: Reason codes
`Decision.reasons` currently lists every feature name. Return up to 3 reason codes for the
features that pushed the score up the most (largest positive contribution = weight x value).
Output must be deterministic. Map feature names to readable codes. Add tests.

### FEAT-203: Batch endpoint
Add `POST /score/batch` with body `{"transactions": [...]}` (at most 100). One bad item must
not fail the batch: return a per-item error with its index. Transactions for the same account
in one batch must be scored in timestamp order so velocity sees earlier items. Return results
in the caller's order. Add tests through `api.handle` (no socket needed).

### FEAT-204: Amount drift monitor
Implement `population_stability_index` in `monitoring.py` and a report function that bins
live amounts with `config.drift.amount_edges`, compares them with `baseline_shares` and
alerts when PSI is above `psi_alert`. Empty bins must not crash. Add tests.

---

## Part C: optimisation

### PERF-301: Scoring is slow for heavy users
`python bench.py` shows the latency per decision for an account with 20,000 prior transactions.
Product wants under 1 ms on this benchmark with no change to any feature value. Find where
the time goes (profile first: `python -m cProfile -s cumtime bench.py | head -30`), fix it,
and prove that features are unchanged (for example a test comparing old and new paths on
random data, including out-of-order arrivals).

---

## Part D: review AI-generated code

### REVIEW-401: Review the assistant's patch for FEAT-201
`reviews/ai_patch_feat201.diff` is what an assistant produced when asked for FEAT-201. It
"passes the tests". Do not apply it yet. In 15 minutes, write review comments as you would on
a pull request: what is wrong, why it matters in a bank's production system, and what you would
ask for instead. Then decide: request changes, or approve. Apply it to a scratch copy
(`patch -p1 < reviews/ai_patch_feat201.diff`) only to confirm a suspicion.

---

## Stretch drills (use your own repo or an open-source one)

1. Ask the assistant to plant one subtle bug and write a two-line symptom report without
   telling you where. Find it in 20 minutes.
2. Ask the assistant to write a short feature spec for this repo that touches at least three
   modules. Build it in 20 minutes with tests.
3. Explain the whole request path (`api.handle` to `Decision.to_dict`) in 3 minutes without notes.
