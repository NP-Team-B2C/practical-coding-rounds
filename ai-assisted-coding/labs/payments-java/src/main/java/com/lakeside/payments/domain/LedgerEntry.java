package com.lakeside.payments.domain;

import java.math.BigDecimal;
import java.time.Instant;

/** One line in an account's ledger. Amount is always positive; the type says which way it moved. */
public record LedgerEntry(
        long sequence,
        String accountId,
        String transferId,
        EntryType type,
        BigDecimal amount,
        BigDecimal balanceAfter,
        String description,
        Instant createdAt) {
}
