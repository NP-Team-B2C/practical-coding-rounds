# FEAT-01: Reverse a transfer within 24 hours: reference write-up

> Spoilers. Finish the drill and explain your own work out loud before you read this.

## Approach

1. Clarify: does the fee come back? (Yes.) What if the receiver already spent it? (Refuse.)
2. Patterns: `transfer()` for checks-then-post and the private `post()` helper for ledger entries;
   `synchronized` so balance checks and updates do not interleave.
3. Slices: service method with every check first; controller endpoint; tests with a frozen clock.

## Prompts that work

Examples of scoped prompts for Claude Code. Yours will differ; what matters is the shape: one step, clear context, a check to run.

1. "Read TransferService and docs/RULES.md. Plan a reverse(transferId) method: checks, ledger entries and status change, and where the 24-hour window is checked. Plan only."
2. "Implement it and POST /transfers/{id}/reverse. Tests: instant transfer reversed with fee refunded, exactly 24h allowed, 24h+1s refused, already reversed, receiver spent the money, unknown id, and the daily limit after a reversal. Run ./mvnw test."

## The change

```diff
--- a/src/main/java/com/lakeside/payments/service/TransferService.java
+++ b/src/main/java/com/lakeside/payments/service/TransferService.java
@@ -14,4 +14,5 @@
 
 import java.math.BigDecimal;
+import java.time.Duration;
 import java.time.Instant;
 import java.util.Objects;
@@ -24,4 +25,6 @@
 @Service
 public class TransferService {
+    static final Duration REVERSAL_WINDOW = Duration.ofHours(24);
+
     private final AccountRepository accounts;
     private final TransferRepository transfers;
@@ -92,4 +95,33 @@
     }
 
+    /**
+     * Reverse a completed transfer within 24 hours: the receiver gives the amount back and the sender
+     * gets the amount and the fee back. Every check runs before any balance changes.
+     */
+    public synchronized Transfer reverse(String transferId) {
+        Transfer transfer = get(transferId);
+        if (transfer.getStatus() == TransferStatus.REVERSED) {
+            throw ApiException.conflict("already_reversed", "transfer " + transferId + " is already reversed");
+        }
+        Instant now = time.now();
+        if (Duration.between(transfer.getCreatedAt(), now).compareTo(REVERSAL_WINDOW) > 0) {
+            throw ApiException.conflict("reversal_window_closed", "transfers can be reversed for 24 hours");
+        }
+        Account from = accounts.get(transfer.getFromAccountId());
+        Account to = accounts.get(transfer.getToAccountId());
+        if (to.getBalance().compareTo(transfer.getAmount()) < 0) {
+            throw ApiException.conflict("insufficient_funds_for_reversal", "the receiver no longer has " + transfer.getAmount());
+        }
+        post(to, transfer, EntryType.DEBIT, transfer.getAmount(), "Reversal of " + transfer.getId(), now);
+        if (transfer.getFee().signum() > 0) {
+            post(accounts.get(AccountRepository.FEE_ACCOUNT_ID), transfer, EntryType.DEBIT, transfer.getFee(),
+                    "Fee refund for " + transfer.getId(), now);
+            post(from, transfer, EntryType.CREDIT, transfer.getFee(), "Fee refund for " + transfer.getId(), now);
+        }
+        post(from, transfer, EntryType.CREDIT, transfer.getAmount(), "Reversal of " + transfer.getId(), now);
+        transfer.setStatus(TransferStatus.REVERSED);
+        return transfer;
+    }
+
     /** Apply one ledger entry: update the balance and record the entry with the new balance. */
     private void post(Account account, Transfer transfer, EntryType type, BigDecimal amount, String description, Instant at) {

--- a/src/main/java/com/lakeside/payments/web/TransferController.java
+++ b/src/main/java/com/lakeside/payments/web/TransferController.java
@@ -31,4 +31,9 @@
     }
 
+    @PostMapping("/{id}/reverse")
+    public Views.TransferView reverse(@PathVariable String id) {
+        return Views.TransferView.of(transfers.reverse(id));
+    }
+
     @GetMapping("/{id}")
     public Views.TransferView get(@PathVariable String id) {

--- a/src/test/java/com/lakeside/payments/TransferReversalTest.java
+++ b/src/test/java/com/lakeside/payments/TransferReversalTest.java
@@ -0,0 +1,25 @@
+package com.lakeside.payments;
+
+import com.lakeside.payments.domain.Account;
+import org.junit.jupiter.api.Test;
+
+import java.time.Instant;
+
+import static org.assertj.core.api.Assertions.assertThat;
+import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
+
+class TransferReversalTest extends ApiTestSupport {
+
+    @Test
+    void reversesAnInstantTransferIncludingTheFee() throws Exception {
+        Account a = account("200.00");
+        Account b = account("0.00");
+        time.freeze(Instant.parse("2026-06-01T09:00:00Z"));
+        String json = transfer(key(), a.getId(), b.getId(), "100.00", true).andReturn().getResponse().getContentAsString();
+        String id = json.replaceAll(".*\"id\":\"([^\"]+)\".*", "$1");
+        mvc.perform(post("/transfers/" + id + "/reverse")).andExpect(jsonPath("$.status").value("REVERSED"));
+        assertThat(a.getBalance()).isEqualByComparingTo("200.00");
+        assertThat(b.getBalance()).isEqualByComparingTo("0.00");
+    }
+}
```

## Explaining it in five minutes

- What: support can reverse a transfer within 24 hours.
- Design: same style as transfer(): all checks first, then ledger entries through the existing
  post() helper, then the status change; synchronized like transfer().
- Tests: money and ledger after reversal, each refusal, the window boundary, and the daily limit.

## Follow-up questions

- **Should reversal need the receiver's consent?** For transfers between a customer's own accounts no; between different customers it usually goes through a dispute process.

## Check your work

```bash
python drill.py check
```
