package com.example.savings.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Embedded;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;

/** A savings product such as SAV-REGULAR. Holds the currency and the interest rate. */
@Entity
public class Product {

    @Id
    private String productCode;

    @Column(nullable = false, length = 3)
    private String currencyCode;

    @Embedded
    private InterestRate interestRate;

    protected Product() {
    }

    public Product(String productCode, String currencyCode, InterestRate interestRate) {
        this.productCode = productCode;
        this.currencyCode = currencyCode;
        this.interestRate = interestRate;
    }

    public String getProductCode() { return productCode; }
    public String getCurrencyCode() { return currencyCode; }
    public InterestRate getInterestRate() { return interestRate; }
}
