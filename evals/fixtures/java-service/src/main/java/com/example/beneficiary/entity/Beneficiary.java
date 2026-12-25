package com.example.beneficiary.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;

/** A payee a customer has registered. The nickname is optional. */
@Entity
public class Beneficiary {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false)
    private String customerRef;

    @Column(nullable = false)
    private String name;

    private String nickname;

    private boolean active = true;

    protected Beneficiary() {
    }

    public Beneficiary(String customerRef, String name, String nickname) {
        this.customerRef = customerRef;
        this.name = name;
        this.nickname = nickname;
    }

    public Long getId() { return id; }
    public String getCustomerRef() { return customerRef; }
    public String getName() { return name; }
    public String getNickname() { return nickname; }
    public boolean isActive() { return active; }
}
