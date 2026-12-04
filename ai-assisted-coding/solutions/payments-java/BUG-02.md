# BUG-02: Instant transfer fees are a cent short: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`FeeCalculator.feeFor` rounds the instant fee with `RoundingMode.DOWN`. The rule is half up, so any
amount whose 1.5% ends in half a cent or more is a cent short ($12.345 becomes $12.34).

## How to find it quickly

1. The report says round amounts are fine and the error is a cent: that is rounding.
2. `FeeCalculator.feeFor`: look at `setScale(2, RoundingMode...)`.
3. Check with the finance example: 823.00 x 0.015 = 12.345.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read FeeCalculator and docs/RULES.md (Fees). Compute the fee for 823.00 step by step with the current code and with the rule. Then add tests for 823.00, 333.33 and 101.10, fix the rounding, and run ./mvnw test."

## The change

```diff
--- a/src/main/java/com/lakeside/payments/service/FeeCalculator.java
+++ b/src/main/java/com/lakeside/payments/service/FeeCalculator.java
@@ -17,5 +17,5 @@
             return BigDecimal.ZERO.setScale(2);
         }
-        BigDecimal fee = amount.multiply(INSTANT_RATE).setScale(2, RoundingMode.DOWN);
+        BigDecimal fee = amount.multiply(INSTANT_RATE).setScale(2, RoundingMode.HALF_UP);
         return fee.max(MIN_INSTANT_FEE).min(MAX_INSTANT_FEE);
     }
```

## A regression test

```java
@Test
void instantFeeRoundsHalfUp() {
    assertThat(new FeeCalculator().feeFor(new BigDecimal("823.00"), true)).isEqualByComparingTo("12.35");
}
```

## Explaining it in five minutes

- Symptom: some instant fees a cent low.
- Root cause: truncation (DOWN) instead of HALF_UP.
- Fix: HALF_UP, matching the pricing rule; min and max still applied after rounding.
- Tests: amounts on both sides of a half cent, plus the API charging the rounded fee.

## Follow-up questions

- **Why not HALF_EVEN?** Banker's rounding is common in accounting, but the published rule says half up; changing it is a pricing decision.

## Traps

- Using double arithmetic and Math.round.

## Check your work

```bash
python drill.py check
```
