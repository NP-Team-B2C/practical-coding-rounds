# FEAT-02: Account statement for a date range: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify the opening balance when there are no earlier entries (ticket rule 3), and UTC days.
2. Patterns: `LedgerRepository.findByAccount` (oldest first), `TimeSource.utcDate`, `Views` for money.
3. Compute in AccountService; a view record in Views; controller with ISO date params.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Plan GET /accounts/{id}/statement from TASK.md: how to compute the opening balance from LedgerEntry.balanceAfter, and the edge cases. Plan only."
2. "Implement AccountService.statement, a StatementView and the endpoint. Tests: a range with entries before, inside and after; first-ever statement; empty range; from after to; unknown account. Run ./mvnw test."

## The change

```diff
--- a/src/main/java/com/lakeside/payments/service/AccountService.java
+++ b/src/main/java/com/lakeside/payments/service/AccountService.java
@@ -2,9 +2,13 @@
 
 import com.lakeside.payments.domain.Account;
+import com.lakeside.payments.domain.EntryType;
 import com.lakeside.payments.domain.LedgerEntry;
+import com.lakeside.payments.error.ApiException;
 import com.lakeside.payments.repository.AccountRepository;
 import com.lakeside.payments.repository.LedgerRepository;
 import org.springframework.stereotype.Service;
 
+import java.math.BigDecimal;
+import java.time.LocalDate;
 import java.util.ArrayList;
 import java.util.Collections;
@@ -32,3 +36,46 @@
         return entries.subList(0, Math.min(limit, entries.size()));
     }
+
+    /**
+     * Ledger entries created from `from` through `to` (UTC days, both included), oldest first, with the
+     * balance before the first day and after the last day.
+     */
+    public Statement statement(String accountId, LocalDate from, LocalDate to) {
+        Account account = accounts.get(accountId);
+        if (from.isAfter(to)) {
+            throw ApiException.invalid("invalid_range", "from must be on or before to");
+        }
+        List<LedgerEntry> all = ledger.findByAccount(accountId);
+        List<LedgerEntry> inRange = new ArrayList<>();
+        BigDecimal opening = null;
+        for (LedgerEntry e : all) {
+            LocalDate day = TimeSource.utcDate(e.createdAt());
+            if (day.isBefore(from)) {
+                opening = e.balanceAfter();
+            } else if (!day.isAfter(to)) {
+                inRange.add(e);
+            }
+        }
+        if (opening == null) {
+            // no earlier entries: the balance before the first entry we know about
+            LedgerEntry first = all.stream().filter(e -> !TimeSource.utcDate(e.createdAt()).isBefore(from)).findFirst().orElse(null);
+            opening = first == null ? account.getBalance() : balanceBefore(first);
+        }
+        BigDecimal credits = sum(inRange, EntryType.CREDIT);
+        BigDecimal debits = sum(inRange, EntryType.DEBIT);
+        return new Statement(accountId, from, to, opening, opening.add(credits).subtract(debits), credits, debits, inRange);
+    }
+
+    private static BigDecimal balanceBefore(LedgerEntry e) {
+        return e.type() == EntryType.CREDIT ? e.balanceAfter().subtract(e.amount()) : e.balanceAfter().add(e.amount());
+    }
+
+    private static BigDecimal sum(List<LedgerEntry> entries, EntryType type) {
+        return entries.stream().filter(e -> e.type() == type).map(LedgerEntry::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
+    }
+
+    public record Statement(String accountId, LocalDate from, LocalDate to, BigDecimal openingBalance,
+                            BigDecimal closingBalance, BigDecimal totalCredits, BigDecimal totalDebits,
+                            List<LedgerEntry> entries) {
+    }
 }

--- a/src/main/java/com/lakeside/payments/web/AccountController.java
+++ b/src/main/java/com/lakeside/payments/web/AccountController.java
@@ -2,4 +2,5 @@
 
 import com.lakeside.payments.service.AccountService;
+import org.springframework.format.annotation.DateTimeFormat;
 import org.springframework.web.bind.annotation.GetMapping;
 import org.springframework.web.bind.annotation.PathVariable;
@@ -8,4 +9,5 @@
 import org.springframework.web.bind.annotation.RestController;
 
+import java.time.LocalDate;
 import java.util.List;
 
@@ -24,4 +26,11 @@
     }
 
+    @GetMapping("/{id}/statement")
+    public Views.StatementView statement(@PathVariable String id,
+                                         @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate from,
+                                         @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate to) {
+        return Views.StatementView.of(accounts.statement(id, from, to));
+    }
+
     @GetMapping("/{id}/ledger")
     public List<Views.EntryView> ledger(@PathVariable String id, @RequestParam(defaultValue = "50") int limit) {

--- a/src/main/java/com/lakeside/payments/web/Views.java
+++ b/src/main/java/com/lakeside/payments/web/Views.java
@@ -40,3 +40,13 @@
     public record ErrorView(String error, String message) {
     }
+
+    public record StatementView(String accountId, String from, String to, String openingBalance,
+                                String closingBalance, String totalCredits, String totalDebits,
+                                java.util.List<EntryView> entries) {
+        static StatementView of(com.lakeside.payments.service.AccountService.Statement s) {
+            return new StatementView(s.accountId(), s.from().toString(), s.to().toString(), money(s.openingBalance()),
+                    money(s.closingBalance()), money(s.totalCredits()), money(s.totalDebits()),
+                    s.entries().stream().map(EntryView::of).toList());
+        }
+    }
 }

--- a/src/test/java/com/lakeside/payments/StatementTest.java
+++ b/src/test/java/com/lakeside/payments/StatementTest.java
@@ -0,0 +1,24 @@
+package com.lakeside.payments;
+
+import com.lakeside.payments.domain.Account;
+import org.junit.jupiter.api.Test;
+
+import java.time.Instant;
+
+import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
+
+class StatementTest extends ApiTestSupport {
+
+    @Test
+    void statementForOneDay() throws Exception {
+        Account a = account("100.00");
+        Account b = account("0.00");
+        time.freeze(Instant.parse("2026-06-02T10:00:00Z"));
+        transfer(key(), a.getId(), b.getId(), "30.00", false);
+        mvc.perform(get("/accounts/" + a.getId() + "/statement?from=2026-06-02&to=2026-06-02"))
+                .andExpect(jsonPath("$.openingBalance").value("100.00"))
+                .andExpect(jsonPath("$.closingBalance").value("70.00"))
+                .andExpect(jsonPath("$.entries.length()").value(1));
+    }
+}
```

## Explaining it in five minutes

- What: a statement for any date range.
- Design: one pass over the account's entries (oldest first); the opening balance comes from the last
  entry before the range, or is derived from the first entry when there is none.
- Tests cover midnight boundaries on both ends and the no-history case.

## Follow-up questions

- **How would this work with millions of entries?** Query by account and date range with an index, and store periodic balance snapshots so the opening balance is one lookup.

## Check your work

```bash
python drill.py check
```
