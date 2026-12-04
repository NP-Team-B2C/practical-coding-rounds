package com.lakeside.payments.service;

import com.lakeside.payments.domain.Account;
import com.lakeside.payments.domain.LedgerEntry;
import com.lakeside.payments.repository.AccountRepository;
import com.lakeside.payments.repository.LedgerRepository;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

@Service
public class AccountService {
    private final AccountRepository accounts;
    private final LedgerRepository ledger;

    public AccountService(AccountRepository accounts, LedgerRepository ledger) {
        this.accounts = accounts;
        this.ledger = ledger;
    }

    public Account get(String accountId) {
        return accounts.get(accountId);
    }

    /** Newest first. */
    public List<LedgerEntry> recentEntries(String accountId, int limit) {
        accounts.get(accountId);
        List<LedgerEntry> entries = new ArrayList<>(ledger.findByAccount(accountId));
        Collections.reverse(entries);
        return entries.subList(0, Math.min(limit, entries.size()));
    }
}
