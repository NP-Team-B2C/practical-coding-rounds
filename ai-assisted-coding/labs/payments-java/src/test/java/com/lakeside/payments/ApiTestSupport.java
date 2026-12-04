package com.lakeside.payments;

import com.lakeside.payments.domain.Account;
import com.lakeside.payments.domain.AccountStatus;
import com.lakeside.payments.repository.AccountRepository;
import com.lakeside.payments.service.TimeSource;
import org.junit.jupiter.api.AfterEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;

import java.math.BigDecimal;
import java.util.UUID;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * Base class for API tests. The Spring context is shared between tests, so every test creates its
 * own accounts (unique ids) instead of relying on the demo data.
 */
@SpringBootTest
@AutoConfigureMockMvc
abstract class ApiTestSupport {
    @Autowired
    protected MockMvc mvc;
    @Autowired
    protected AccountRepository accounts;
    @Autowired
    protected TimeSource time;

    @AfterEach
    void unfreezeClock() {
        time.unfreeze();
    }

    protected Account account(String balance) {
        return account(balance, "5000.00");
    }

    protected Account account(String balance, String dailyLimit) {
        String id = "ACC-T" + UUID.randomUUID().toString().substring(0, 8);
        return accounts.save(new Account(id, "Test owner", new BigDecimal(balance), new BigDecimal(dailyLimit), AccountStatus.ACTIVE));
    }

    protected ResultActions transfer(String key, String from, String to, String amount, boolean instant) throws Exception {
        String body = String.format("{\"fromAccountId\":\"%s\",\"toAccountId\":\"%s\",\"amount\":\"%s\",\"instant\":%s}",
                from, to, amount, instant);
        var request = post("/transfers").contentType(MediaType.APPLICATION_JSON).content(body);
        if (key != null) {
            request.header("Idempotency-Key", key);
        }
        return mvc.perform(request);
    }

    protected static String key() {
        return UUID.randomUUID().toString();
    }
}
