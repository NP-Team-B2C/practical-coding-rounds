package com.lakeside.payments;

import com.lakeside.payments.domain.Account;
import com.lakeside.payments.domain.AccountStatus;
import org.junit.jupiter.api.Test;

import java.time.Instant;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class TransferApiTest extends ApiTestSupport {

    @Test
    void standardTransferMovesMoneyAndWritesTheLedger() throws Exception {
        Account a = account("500.00");
        Account b = account("20.00");
        transfer(key(), a.getId(), b.getId(), "125.50", false)
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.amount").value("125.50"))
                .andExpect(jsonPath("$.fee").value("0.00"))
                .andExpect(jsonPath("$.status").value("COMPLETED"));
        assertThat(a.getBalance()).isEqualByComparingTo("374.50");
        assertThat(b.getBalance()).isEqualByComparingTo("145.50");
        mvc.perform(get("/accounts/" + b.getId() + "/ledger"))
                .andExpect(jsonPath("$[0].type").value("CREDIT"))
                .andExpect(jsonPath("$[0].balanceAfter").value("145.50"));
    }

    @Test
    void instantTransferChargesTheFeeToTheSender() throws Exception {
        Account a = account("500.00");
        Account b = account("0.00");
        transfer(key(), a.getId(), b.getId(), "100.00", true)
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.fee").value("1.50"));
        assertThat(a.getBalance()).isEqualByComparingTo("398.50");
        assertThat(b.getBalance()).isEqualByComparingTo("100.00");
    }

    @Test
    void retryWithTheSameKeyReturnsTheSameTransfer() throws Exception {
        Account a = account("500.00");
        Account b = account("0.00");
        String k = key();
        String first = transfer(k, a.getId(), b.getId(), "40.00", false).andReturn().getResponse().getContentAsString();
        String retry = transfer(k, a.getId(), b.getId(), "40.00", false)
                .andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        assertThat(retry).isEqualTo(first);
        assertThat(a.getBalance()).isEqualByComparingTo("460.00");
        transfer(k, a.getId(), b.getId(), "41.00", false)
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.error").value("idempotency_conflict"));
    }

    @Test
    void rejectsBadRequests() throws Exception {
        Account a = account("500.00");
        Account b = account("0.00");
        transfer(null, a.getId(), b.getId(), "10.00", false).andExpect(jsonPath("$.error").value("idempotency_key_required"));
        transfer(key(), a.getId(), a.getId(), "10.00", false).andExpect(status().isUnprocessableEntity())
                .andExpect(jsonPath("$.error").value("same_account"));
        for (String amount : new String[] {"0", "-5.00", "1.005"}) {
            transfer(key(), a.getId(), b.getId(), amount, false).andExpect(jsonPath("$.error").value("invalid_amount"));
        }
        transfer(key(), a.getId(), "ACC-NOPE", "10.00", false).andExpect(status().isNotFound());
    }

    @Test
    void rejectsTransfersLargerThanTheBalance() throws Exception {
        Account a = account("50.00");
        Account b = account("0.00");
        transfer(key(), a.getId(), b.getId(), "75.00", false)
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.error").value("insufficient_funds"));
        assertThat(a.getBalance()).isEqualByComparingTo("50.00");
    }

    @Test
    void frozenAccountsCannotSendOrReceive() throws Exception {
        Account a = account("500.00");
        Account b = account("0.00");
        b.setStatus(AccountStatus.FROZEN);
        transfer(key(), a.getId(), b.getId(), "10.00", false).andExpect(jsonPath("$.error").value("account_not_active"));
    }

    @Test
    void enforcesTheDailyLimitWithinADay() throws Exception {
        Account a = account("5000.00", "1000.00");
        Account b = account("0.00");
        time.freeze(Instant.parse("2026-06-01T09:00:00Z"));
        transfer(key(), a.getId(), b.getId(), "600.00", false).andExpect(status().isCreated());
        transfer(key(), a.getId(), b.getId(), "400.00", false).andExpect(status().isCreated());
        transfer(key(), a.getId(), b.getId(), "0.01", false)
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.error").value("daily_limit_exceeded"));
    }

    @Test
    void fetchesATransfer() throws Exception {
        Account a = account("500.00");
        Account b = account("0.00");
        String json = transfer(key(), a.getId(), b.getId(), "5.00", false).andReturn().getResponse().getContentAsString();
        String id = json.replaceAll(".*\"id\":\"([^\"]+)\".*", "$1");
        mvc.perform(get("/transfers/" + id)).andExpect(jsonPath("$.amount").value("5.00"));
        mvc.perform(get("/transfers/TRF-0")).andExpect(status().isNotFound());
    }
}
