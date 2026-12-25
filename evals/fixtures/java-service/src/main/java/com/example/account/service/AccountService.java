package com.example.account.service;

import com.example.account.dto.AccountDetailsResponse;
import com.example.account.entity.Account;
import com.example.account.repository.AccountRepository;
import java.time.format.DateTimeFormatter;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

/** Read operations on accounts. */
@Service
public class AccountService {

    private static final DateTimeFormatter LEGACY_DATE = DateTimeFormatter.ofPattern("dd-MM-yyyy");

    private final AccountRepository accounts;

    public AccountService(AccountRepository accounts) {
        this.accounts = accounts;
    }

    /** Returns the public view of one account, or 404 when it does not exist. */
    @Transactional(readOnly = true)
    public AccountDetailsResponse getDetails(Long accountId) {
        Account account = accounts.findById(accountId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "account not found"));
        String lastStatement = account.getLastStatementDate() == null
                ? null : account.getLastStatementDate().format(LEGACY_DATE);
        return new AccountDetailsResponse(
                account.getId(),
                mask(account.getAccountNumber()),
                account.getAccountType(),
                account.getStatus(),
                lastStatement);
    }

    private static String mask(String accountNumber) {
        int visible = Math.min(4, accountNumber.length());
        return "X".repeat(accountNumber.length() - visible) + accountNumber.substring(accountNumber.length() - visible);
    }
}
