# BUG-03: The daily limit never resets: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Root cause

The daily-limit sum in `TransferService.transfer` filters on status but not on date, so it adds up
every completed transfer the account ever sent. The UTC date filter is missing.

## How to find it quickly

1. "Remembers everything" suggests a missing time filter.
2. Read the stream that computes `sentToday`: which filters does it apply?
3. `TimeSource` already has `today()` and `utcDate(...)` for this.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Explain how sentToday is computed in TransferService and what it should include per docs/RULES.md. Then write a test with the clock frozen on two different UTC days, fix the filter, and run ./mvnw test."

## The change

```diff
--- a/src/main/java/com/lakeside/payments/service/TransferService.java
+++ b/src/main/java/com/lakeside/payments/service/TransferService.java
@@ -68,4 +68,5 @@
         BigDecimal sentToday = transfers.findByFromAccount(from.getId()).stream()
                 .filter(t -> t.getStatus() == TransferStatus.COMPLETED)
+                .filter(t -> TimeSource.utcDate(t.getCreatedAt()).equals(time.today()))
                 .map(Transfer::getAmount)
                 .reduce(BigDecimal.ZERO, BigDecimal::add);
```

## A regression test

```java
@Test
void yesterdaysTransfersDoNotCount() throws Exception {
    Account a = account("5000.00", "1000.00");
    Account b = account("0.00");
    time.freeze(Instant.parse("2026-06-01T22:00:00Z"));
    transfer(key(), a.getId(), b.getId(), "900.00", false).andExpect(status().isCreated());
    time.freeze(Instant.parse("2026-06-02T08:00:00Z"));
    transfer(key(), a.getId(), b.getId(), "900.00", false).andExpect(status().isCreated());
}
```

## Explaining it in five minutes

- Symptom: the daily limit never reset.
- Root cause: the sum had no date filter.
- Fix: keep only transfers whose UTC date is today, using TimeSource. Tests freeze the clock just
  before and after midnight UTC.

## Follow-up questions

- **What about customers far from UTC?** Their 'day' starts at a different local time; if product wants local days, store the account's time zone and compute the day there.

## Traps

- Using LocalDate.now() (server time zone) instead of the TimeSource.

## Check your work

```bash
python drill.py check
```
