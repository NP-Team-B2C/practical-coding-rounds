package com.lakeside.payments.service;

import java.math.BigDecimal;

public record TransferRequest(String fromAccountId, String toAccountId, BigDecimal amount, boolean instant) {
}
