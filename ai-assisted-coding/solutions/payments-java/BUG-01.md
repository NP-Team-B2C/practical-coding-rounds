# BUG-01: Customers cannot send their whole balance: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

`TransferService.transfer` refuses when `from.getBalance().compareTo(total) <= 0`. That refuses
equality too, so a customer can never empty the account. The rule allows a balance of exactly 0.00.

## How to find it quickly

1. The report has a perfect boundary: $250.00 fails, $249.99 works.
2. `grep -n insufficient_funds -r src/main` lands on the only check.
3. `compareTo` returns -1, 0 or 1; `<= 0` includes 0 (equal).

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Find where insufficient_funds is decided in src/main and explain the comparison for balance 250.00 and amount 250.00. Then add a MockMvc test for the exact balance (standard and instant), fix it, and run ./mvnw test."

## The change

```diff
--- a/src/main/java/com/lakeside/payments/service/TransferService.java
+++ b/src/main/java/com/lakeside/payments/service/TransferService.java
@@ -63,5 +63,5 @@
         BigDecimal fee = fees.feeFor(amount, request.instant());
         BigDecimal total = amount.add(fee);
-        if (from.getBalance().compareTo(total) <= 0) {
+        if (from.getBalance().compareTo(total) < 0) {
             throw ApiException.conflict("insufficient_funds", "balance " + from.getBalance() + " is less than " + total);
         }
```

## A regression test

```java
@Test
void canSendTheExactBalance() throws Exception {
    Account a = account("250.00");
    Account b = account("0.00");
    transfer(key(), a.getId(), b.getId(), "250.00", false).andExpect(status().isCreated());
    assertThat(a.getBalance()).isEqualByComparingTo("0.00");
}
```

## Explaining it in five minutes

- Symptom: sending the whole balance was refused.
- Root cause: `compareTo(total) <= 0` also matched equality.
- Fix: `< 0`. Tests: exact balance standard and instant (fee included), one cent more refused.

## Follow-up questions

- **Why compareTo and not equals?** BigDecimal.equals compares scale too (250.0 != 250.00); compareTo compares the value.

## Traps

- Subtracting a cent from total, or comparing doubles.

## Check your work

```bash
python drill.py check
```
