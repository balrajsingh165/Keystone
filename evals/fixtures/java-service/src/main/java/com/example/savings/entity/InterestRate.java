package com.example.savings.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

/** Annual interest rate of a product, as a percentage (for example 3.5 means 3.5% a year). */
@Embeddable
public class InterestRate {

    @Column(name = "annual_rate_percent")
    private double annualRatePercent;

    protected InterestRate() {
    }

    public InterestRate(double annualRatePercent) {
        this.annualRatePercent = annualRatePercent;
    }

    public double getAnnualRatePercent() {
        return annualRatePercent;
    }
}
