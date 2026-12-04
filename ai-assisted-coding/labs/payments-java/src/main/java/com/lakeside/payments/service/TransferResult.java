package com.lakeside.payments.service;

import com.lakeside.payments.domain.Transfer;

/** created is false when the request was a retry of an earlier one with the same idempotency key. */
public record TransferResult(Transfer transfer, boolean created) {
}
