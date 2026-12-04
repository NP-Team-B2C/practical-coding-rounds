package com.lakeside.payments.web;

import com.lakeside.payments.domain.Account;
import com.lakeside.payments.domain.LedgerEntry;
import com.lakeside.payments.domain.Transfer;

import java.math.BigDecimal;

/** JSON shapes. Money is sent as a string with two decimals ("250.00") so clients never see float rounding. */
public final class Views {
    private Views() {
    }

    static String money(BigDecimal value) {
        return value.setScale(2).toPlainString();
    }

    public record AccountView(String id, String owner, String balance, String dailyLimit, String status) {
        static AccountView of(Account a) {
            return new AccountView(a.getId(), a.getOwner(), money(a.getBalance()), money(a.getDailyLimit()), a.getStatus().name());
        }
    }

    public record TransferView(String id, String fromAccountId, String toAccountId, String amount, String fee,
                               boolean instant, String status, String createdAt) {
        static TransferView of(Transfer t) {
            return new TransferView(t.getId(), t.getFromAccountId(), t.getToAccountId(), money(t.getAmount()),
                    money(t.getFee()), t.isInstant(), t.getStatus().name(), t.getCreatedAt().toString());
        }
    }

    public record EntryView(long sequence, String transferId, String type, String amount, String balanceAfter,
                            String description, String createdAt) {
        static EntryView of(LedgerEntry e) {
            return new EntryView(e.sequence(), e.transferId(), e.type().name(), money(e.amount()),
                    money(e.balanceAfter()), e.description(), e.createdAt().toString());
        }
    }

    public record ErrorView(String error, String message) {
    }
}
