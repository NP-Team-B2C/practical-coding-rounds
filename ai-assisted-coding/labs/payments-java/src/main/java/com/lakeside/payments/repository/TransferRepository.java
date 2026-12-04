package com.lakeside.payments.repository;

import com.lakeside.payments.domain.Transfer;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

@Repository
public class TransferRepository {
    private final Map<String, Transfer> byId = new ConcurrentHashMap<>();
    private final Map<String, Transfer> byIdempotencyKey = new ConcurrentHashMap<>();
    private final AtomicLong sequence = new AtomicLong(1000);

    public String nextId() {
        return "TRF-" + sequence.incrementAndGet();
    }

    public Transfer save(Transfer transfer) {
        byId.put(transfer.getId(), transfer);
        byIdempotencyKey.put(transfer.getIdempotencyKey(), transfer);
        return transfer;
    }

    public Optional<Transfer> findById(String id) {
        return Optional.ofNullable(byId.get(id));
    }

    public Optional<Transfer> findByIdempotencyKey(String key) {
        return Optional.ofNullable(byIdempotencyKey.get(key));
    }

    /** Transfers sent from an account, in no particular order. */
    public List<Transfer> findByFromAccount(String accountId) {
        return byId.values().stream().filter(t -> t.getFromAccountId().equals(accountId)).toList();
    }
}
