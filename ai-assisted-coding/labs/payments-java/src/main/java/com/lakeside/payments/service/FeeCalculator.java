package com.lakeside.payments.service;

import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.math.RoundingMode;

/** Transfer fees (docs/RULES.md, "Fees"). Standard transfers are free. */
@Component
public class FeeCalculator {
    static final BigDecimal INSTANT_RATE = new BigDecimal("0.015");
    static final BigDecimal MIN_INSTANT_FEE = new BigDecimal("0.25");
    static final BigDecimal MAX_INSTANT_FEE = new BigDecimal("15.00");

    public BigDecimal feeFor(BigDecimal amount, boolean instant) {
        if (!instant) {
            return BigDecimal.ZERO.setScale(2);
        }
        BigDecimal fee = amount.multiply(INSTANT_RATE).setScale(2, RoundingMode.HALF_UP);
        return fee.max(MIN_INSTANT_FEE).min(MAX_INSTANT_FEE);
    }
}
