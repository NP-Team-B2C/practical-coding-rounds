package com.lakeside.payments.domain;

import java.math.BigDecimal;

/** A customer's deposit account. Money is BigDecimal with scale 2 (US dollars). */
public class Account {
    private final String id;
    private final String owner;
    private BigDecimal balance;
    private final BigDecimal dailyLimit;
    private AccountStatus status;

    public Account(String id, String owner, BigDecimal balance, BigDecimal dailyLimit, AccountStatus status) {
        this.id = id;
        this.owner = owner;
        this.balance = balance;
        this.dailyLimit = dailyLimit;
        this.status = status;
    }

    public String getId() { return id; }
    public String getOwner() { return owner; }
    public BigDecimal getBalance() { return balance; }
    public void setBalance(BigDecimal balance) { this.balance = balance; }
    public BigDecimal getDailyLimit() { return dailyLimit; }
    public AccountStatus getStatus() { return status; }
    public void setStatus(AccountStatus status) { this.status = status; }
}
