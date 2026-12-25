package com.example.savings.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import java.math.BigDecimal;

/** A savings account. The currency is on the linked Product. */
@Entity
public class SavingsAccount {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false)
    private String customerRef;

    @ManyToOne(optional = false)
    @JoinColumn(name = "product_code")
    private Product product;

    @Column(nullable = false, precision = 19, scale = 2)
    private BigDecimal balance;

    protected SavingsAccount() {
    }

    public SavingsAccount(String customerRef, Product product, BigDecimal balance) {
        this.customerRef = customerRef;
        this.product = product;
        this.balance = balance;
    }

    public void credit(BigDecimal amount) {
        this.balance = this.balance.add(amount);
    }

    public Long getId() { return id; }
    public String getCustomerRef() { return customerRef; }
    public Product getProduct() { return product; }
    public BigDecimal getBalance() { return balance; }
}
