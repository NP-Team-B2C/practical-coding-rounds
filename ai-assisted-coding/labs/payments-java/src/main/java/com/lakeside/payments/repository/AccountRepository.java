package com.lakeside.payments.repository;

import com.lakeside.payments.domain.Account;
import com.lakeside.payments.domain.AccountStatus;
import com.lakeside.payments.error.ApiException;
import org.springframework.stereotype.Repository;

import java.math.BigDecimal;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/** In-memory accounts. Production uses Postgres behind the same methods. */
@Repository
public class AccountRepository {
    public static final String FEE_ACCOUNT_ID = "ACC-FEES";

    private final Map<String, Account> accounts = new ConcurrentHashMap<>();

    public AccountRepository() {
        // Demo data for local runs; tests create their own accounts.
        save(new Account("ACC-1001", "Jordan Lee", new BigDecimal("2500.00"), new BigDecimal("5000.00"), AccountStatus.ACTIVE));
        save(new Account("ACC-1002", "Sam Rivera", new BigDecimal("800.00"), new BigDecimal("2000.00"), AccountStatus.ACTIVE));
        save(new Account(FEE_ACCOUNT_ID, "Lakeside fee income", new BigDecimal("0.00"), new BigDecimal("0.00"), AccountStatus.ACTIVE));
    }

    public Account save(Account account) {
        accounts.put(account.getId(), account);
        return account;
    }

    public Optional<Account> findById(String id) {
        return Optional.ofNullable(accounts.get(id));
    }

    public Account get(String id) {
        return findById(id).orElseThrow(() -> ApiException.notFound("account " + id));
    }
}
