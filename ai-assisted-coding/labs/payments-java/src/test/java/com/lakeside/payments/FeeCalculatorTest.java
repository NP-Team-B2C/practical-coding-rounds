package com.lakeside.payments;

import com.lakeside.payments.service.FeeCalculator;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;

class FeeCalculatorTest {
    private final FeeCalculator fees = new FeeCalculator();

    @Test
    void standardTransfersAreFree() {
        assertThat(fees.feeFor(new BigDecimal("900.00"), false)).isEqualByComparingTo("0.00");
    }

    @Test
    void instantTransfersCostOneAndAHalfPercent() {
        assertThat(fees.feeFor(new BigDecimal("100.00"), true)).isEqualByComparingTo("1.50");
        assertThat(fees.feeFor(new BigDecimal("640.00"), true)).isEqualByComparingTo("9.60");
    }

    @Test
    void instantFeeHasAFloorAndACap() {
        assertThat(fees.feeFor(new BigDecimal("10.00"), true)).isEqualByComparingTo("0.25");
        assertThat(fees.feeFor(new BigDecimal("2000.00"), true)).isEqualByComparingTo("15.00");
    }
}
