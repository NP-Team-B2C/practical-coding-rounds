package com.lakeside.payments.service;

import org.springframework.stereotype.Component;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;

/** The current time. All business dates are UTC calendar days. Tests freeze it. */
@Component
public class TimeSource {
    private volatile Instant frozen;

    public Instant now() {
        Instant f = frozen;
        return f != null ? f : Instant.now();
    }

    public LocalDate today() {
        return LocalDate.ofInstant(now(), ZoneOffset.UTC);
    }

    public static LocalDate utcDate(Instant instant) {
        return LocalDate.ofInstant(instant, ZoneOffset.UTC);
    }

    public void freeze(Instant at) { frozen = at; }

    public void unfreeze() { frozen = null; }
}
