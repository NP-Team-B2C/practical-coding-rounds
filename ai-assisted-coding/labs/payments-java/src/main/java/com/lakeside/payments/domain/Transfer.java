package com.lakeside.payments.domain;

import java.math.BigDecimal;
import java.time.Instant;

public class Transfer {
    private final String id;
    private final String fromAccountId;
    private final String toAccountId;
    private final BigDecimal amount;
    private final BigDecimal fee;
    private final boolean instant;
    private final String idempotencyKey;
    private final Instant createdAt;
    private TransferStatus status = TransferStatus.COMPLETED;

    public Transfer(String id, String fromAccountId, String toAccountId, BigDecimal amount, BigDecimal fee,
                    boolean instant, String idempotencyKey, Instant createdAt) {
        this.id = id;
        this.fromAccountId = fromAccountId;
        this.toAccountId = toAccountId;
        this.amount = amount;
        this.fee = fee;
        this.instant = instant;
        this.idempotencyKey = idempotencyKey;
        this.createdAt = createdAt;
    }

    public String getId() { return id; }
    public String getFromAccountId() { return fromAccountId; }
    public String getToAccountId() { return toAccountId; }
    public BigDecimal getAmount() { return amount; }
    public BigDecimal getFee() { return fee; }
    public boolean isInstant() { return instant; }
    public String getIdempotencyKey() { return idempotencyKey; }
    public Instant getCreatedAt() { return createdAt; }
    public TransferStatus getStatus() { return status; }
    public void setStatus(TransferStatus status) { this.status = status; }
}
