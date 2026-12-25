package com.example.customer.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;

/** A bank customer. Identified across services by customerRef. */
@Entity
public class Customer {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false, unique = true)
    private String customerRef;

    private String fullName;
    private String mobileNumber;
    private String email;
    private String pan;

    private String addressLine1;
    private String addressLine2;
    private String city;
    private String pinCode;

    protected Customer() {
    }

    public Customer(String customerRef, String fullName) {
        this.customerRef = customerRef;
        this.fullName = fullName;
    }

    public void changeAddress(String line1, String line2, String city, String pinCode) {
        this.addressLine1 = line1;
        this.addressLine2 = line2;
        this.city = city;
        this.pinCode = pinCode;
    }

    public Long getId() { return id; }
    public String getCustomerRef() { return customerRef; }
    public String getFullName() { return fullName; }
    public String getMobileNumber() { return mobileNumber; }
    public String getEmail() { return email; }
    public String getPan() { return pan; }
    public String getAddressLine1() { return addressLine1; }
    public String getAddressLine2() { return addressLine2; }
    public String getCity() { return city; }
    public String getPinCode() { return pinCode; }
}
