package com.example.transfer.service;

import com.example.account.entity.Account;
import com.example.account.repository.AccountRepository;
import com.example.customer.entity.Customer;
import com.example.customer.repository.CustomerRepository;
import com.example.transfer.dto.TransferRequest;
import com.example.transfer.dto.TransferResponse;
import java.util.UUID;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

/** Same-currency transfer between two accounts held at the bank. */
@Service
public class FundsTransferService implements TransferService {

    private final AccountRepository accounts;
    private final CustomerRepository customers;

    public FundsTransferService(AccountRepository accounts, CustomerRepository customers) {
        this.accounts = accounts;
        this.customers = customers;
    }

    /** Debits the source and credits the destination in one transaction. */
    @Override
    @Transactional
    public TransferResponse transfer(TransferRequest request) {
        Customer customer = customers.findByCustomerRef(request.customerRef())
                .orElseThrow(() -> notFound("customer"));
        Account source = accounts.findByAccountNumber(request.sourceAccountNumber())
                .orElseThrow(() -> notFound("source account"));
        Account destination = accounts.findByAccountNumber(request.destinationAccountNumber())
                .orElseThrow(() -> notFound("destination account"));

        source.debit(request.amount());
        destination.credit(request.amount());

        String reference = "TRF-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
        return new TransferResponse(reference, customer.getCustomerRef(), "COMPLETED");
    }

    private static ResponseStatusException notFound(String what) {
        return new ResponseStatusException(HttpStatus.NOT_FOUND, what + " not found");
    }
}
