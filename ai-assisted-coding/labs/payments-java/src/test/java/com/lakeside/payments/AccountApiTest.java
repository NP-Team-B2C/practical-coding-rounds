package com.lakeside.payments;

import com.lakeside.payments.domain.Account;
import org.junit.jupiter.api.Test;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class AccountApiTest extends ApiTestSupport {

    @Test
    void showsAnAccount() throws Exception {
        Account a = account("123.40", "900.00");
        mvc.perform(get("/accounts/" + a.getId()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.balance").value("123.40"))
                .andExpect(jsonPath("$.dailyLimit").value("900.00"))
                .andExpect(jsonPath("$.status").value("ACTIVE"));
    }

    @Test
    void unknownAccountIs404() throws Exception {
        mvc.perform(get("/accounts/ACC-NOPE"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.error").value("not_found"));
    }

    @Test
    void ledgerIsNewestFirst() throws Exception {
        Account a = account("100.00");
        Account b = account("0.00");
        transfer(key(), a.getId(), b.getId(), "10.00", false);
        transfer(key(), a.getId(), b.getId(), "20.00", false);
        mvc.perform(get("/accounts/" + a.getId() + "/ledger"))
                .andExpect(jsonPath("$[0].amount").value("20.00"))
                .andExpect(jsonPath("$[0].balanceAfter").value("70.00"))
                .andExpect(jsonPath("$[1].amount").value("10.00"));
    }
}
