package com.example.account.controller;

import com.example.account.dto.AccountDetailsResponse;
import com.example.account.service.AccountService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Account endpoints. */
@RestController
@RequestMapping("/accounts")
public class AccountController {

    private final AccountService service;

    public AccountController(AccountService service) {
        this.service = service;
    }

    /** Returns the account details shown on the account page of the mobile and web apps. */
    @GetMapping("/{accountId}")
    public AccountDetailsResponse getDetails(@PathVariable Long accountId) {
        return service.getDetails(accountId);
    }
}
