package com.example.account.entity;

import jakarta.persistence.CascadeType;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;
import jakarta.persistence.OneToMany;
import jakarta.persistence.OrderBy;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/** A customer's account with its running balance. */
@Entity
public class Account {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false, unique = true)
    private String accountNumber;

    @Column(nullable = false)
    private String customerRef;

    private String accountType;
    private String status;

    @Column(nullable = false, precision = 19, scale = 2)
    private BigDecimal balance;

    @Column(nullable = false, length = 3)
    private String currency;

    private LocalDate openedOn;
    private LocalDate lastStatementDate;

    @OneToMany(mappedBy = "account", cascade = CascadeType.ALL)
    @OrderBy("bookedAt DESC")
    private List<Transaction> transactions = new ArrayList<>();

    protected Account() {
    }

    public Account(String accountNumber, String customerRef, String accountType,
                   BigDecimal balance, String currency, LocalDate openedOn) {
        this.accountNumber = accountNumber;
        this.customerRef = customerRef;
        this.accountType = accountType;
        this.status = "ACTIVE";
        this.balance = balance;
        this.currency = currency;
        this.openedOn = openedOn;
    }

    public void debit(BigDecimal amount) {
        this.balance = this.balance.subtract(amount);
    }

    public void credit(BigDecimal amount) {
        this.balance = this.balance.add(amount);
    }

    public Long getId() { return id; }
    public String getAccountNumber() { return accountNumber; }
    public String getCustomerRef() { return customerRef; }
    public String getAccountType() { return accountType; }
    public String getStatus() { return status; }
    public BigDecimal getBalance() { return balance; }
    public String getCurrency() { return currency; }
    public LocalDate getOpenedOn() { return openedOn; }
    public LocalDate getLastStatementDate() { return lastStatementDate; }
    public List<Transaction> getTransactions() { return transactions; }
}
