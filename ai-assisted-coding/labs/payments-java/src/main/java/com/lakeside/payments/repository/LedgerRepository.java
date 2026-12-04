package com.lakeside.payments.repository;

import com.lakeside.payments.domain.LedgerEntry;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicLong;

@Repository
public class LedgerRepository {
    private final List<LedgerEntry> entries = new CopyOnWriteArrayList<>();
    private final AtomicLong sequence = new AtomicLong();

    public long nextSequence() {
        return sequence.incrementAndGet();
    }

    public LedgerEntry save(LedgerEntry entry) {
        entries.add(entry);
        return entry;
    }

    /** An account's entries, oldest first (by sequence). */
    public List<LedgerEntry> findByAccount(String accountId) {
        List<LedgerEntry> result = new ArrayList<>();
        for (LedgerEntry e : entries) {
            if (e.accountId().equals(accountId)) {
                result.add(e);
            }
        }
        result.sort(Comparator.comparingLong(LedgerEntry::sequence));
        return result;
    }
}
