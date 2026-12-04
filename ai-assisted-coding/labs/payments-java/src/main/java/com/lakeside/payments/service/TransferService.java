package com.lakeside.payments.service;

import com.lakeside.payments.domain.Account;
import com.lakeside.payments.domain.AccountStatus;
import com.lakeside.payments.domain.EntryType;
import com.lakeside.payments.domain.LedgerEntry;
import com.lakeside.payments.domain.Transfer;
import com.lakeside.payments.domain.TransferStatus;
import com.lakeside.payments.error.ApiException;
import com.lakeside.payments.repository.AccountRepository;
import com.lakeside.payments.repository.LedgerRepository;
import com.lakeside.payments.repository.TransferRepository;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.Objects;

/**
 * Moves money between two Lakeside accounts. The order of checks is in docs/RULES.md ("Transfers").
 * The method is synchronized so that a balance check and the update that follows it cannot interleave
 * with another transfer (good enough for one instance; production uses database locks).
 */
@Service
public class TransferService {
    private final AccountRepository accounts;
    private final TransferRepository transfers;
    private final LedgerRepository ledger;
    private final FeeCalculator fees;
    private final TimeSource time;

    public TransferService(AccountRepository accounts, TransferRepository transfers, LedgerRepository ledger,
                           FeeCalculator fees, TimeSource time) {
        this.accounts = accounts;
        this.transfers = transfers;
        this.ledger = ledger;
        this.fees = fees;
        this.time = time;
    }

    public synchronized TransferResult transfer(TransferRequest request, String idempotencyKey) {
        if (idempotencyKey == null || idempotencyKey.isBlank()) {
            throw ApiException.invalid("idempotency_key_required", "the Idempotency-Key header is required");
        }
        var existing = transfers.findByIdempotencyKey(idempotencyKey);
        if (existing.isPresent()) {
            if (!sameRequest(existing.get(), request)) {
                throw ApiException.conflict("idempotency_conflict", "this Idempotency-Key was used for a different transfer");
            }
            return new TransferResult(existing.get(), false);
        }

        BigDecimal amount = validAmount(request.amount());
        if (Objects.equals(request.fromAccountId(), request.toAccountId())) {
            throw ApiException.invalid("same_account", "cannot transfer to the same account");
        }
        Account from = accounts.get(request.fromAccountId());
        Account to = accounts.get(request.toAccountId());
        if (from.getStatus() != AccountStatus.ACTIVE || to.getStatus() != AccountStatus.ACTIVE) {
            throw ApiException.conflict("account_not_active", "both accounts must be active");
        }

        BigDecimal fee = fees.feeFor(amount, request.instant());
        BigDecimal total = amount.add(fee);
        if (from.getBalance().compareTo(total) < 0) {
            throw ApiException.conflict("insufficient_funds", "balance " + from.getBalance() + " is less than " + total);
        }
        BigDecimal sentToday = transfers.findByFromAccount(from.getId()).stream()
                .filter(t -> t.getStatus() == TransferStatus.COMPLETED)
                .filter(t -> TimeSource.utcDate(t.getCreatedAt()).equals(time.today()))
                .map(Transfer::getAmount)
                .reduce(BigDecimal.ZERO, BigDecimal::add);
        if (sentToday.add(amount).compareTo(from.getDailyLimit()) > 0) {
            throw ApiException.conflict("daily_limit_exceeded",
                    "daily limit " + from.getDailyLimit() + ", already sent " + sentToday);
        }

        Instant now = time.now();
        Transfer transfer = transfers.save(new Transfer(transfers.nextId(), from.getId(), to.getId(), amount, fee,
                request.instant(), idempotencyKey, now));
        post(from, transfer, EntryType.DEBIT, amount, "Transfer to " + to.getId(), now);
        if (fee.signum() > 0) {
            post(from, transfer, EntryType.DEBIT, fee, "Instant transfer fee", now);
            post(accounts.get(AccountRepository.FEE_ACCOUNT_ID), transfer, EntryType.CREDIT, fee, "Fee from " + from.getId(), now);
        }
        post(to, transfer, EntryType.CREDIT, amount, "Transfer from " + from.getId(), now);
        return new TransferResult(transfer, true);
    }

    public Transfer get(String transferId) {
        return transfers.findById(transferId).orElseThrow(() -> ApiException.notFound("transfer " + transferId));
    }

    /** Apply one ledger entry: update the balance and record the entry with the new balance. */
    private void post(Account account, Transfer transfer, EntryType type, BigDecimal amount, String description, Instant at) {
        BigDecimal next = type == EntryType.CREDIT ? account.getBalance().add(amount) : account.getBalance().subtract(amount);
        account.setBalance(next);
        ledger.save(new LedgerEntry(ledger.nextSequence(), account.getId(), transfer.getId(), type, amount, next, description, at));
    }

    private static BigDecimal validAmount(BigDecimal amount) {
        if (amount == null || amount.signum() <= 0) {
            throw ApiException.invalid("invalid_amount", "amount must be positive");
        }
        if (amount.stripTrailingZeros().scale() > 2) {
            throw ApiException.invalid("invalid_amount", "amount can have at most 2 decimal places");
        }
        return amount.setScale(2);
    }

    private static boolean sameRequest(Transfer t, TransferRequest r) {
        return t.getFromAccountId().equals(r.fromAccountId())
                && t.getToAccountId().equals(r.toAccountId())
                && r.amount() != null && t.getAmount().compareTo(r.amount()) == 0
                && t.isInstant() == r.instant();
    }
}
