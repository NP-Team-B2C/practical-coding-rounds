package com.lakeside.payments.web;

import com.lakeside.payments.service.AccountService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/accounts")
public class AccountController {
    private final AccountService accounts;

    public AccountController(AccountService accounts) {
        this.accounts = accounts;
    }

    @GetMapping("/{id}")
    public Views.AccountView get(@PathVariable String id) {
        return Views.AccountView.of(accounts.get(id));
    }

    @GetMapping("/{id}/ledger")
    public List<Views.EntryView> ledger(@PathVariable String id, @RequestParam(defaultValue = "50") int limit) {
        return accounts.recentEntries(id, Math.max(1, Math.min(limit, 200))).stream().map(Views.EntryView::of).toList();
    }
}
