package com.example.customer.repository;

import com.example.customer.entity.Customer;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for customers; custom filters live in CustomerSearchRepositoryImpl. */
public interface CustomerRepository extends JpaRepository<Customer, Long>, CustomerSearchRepository {

    Optional<Customer> findByCustomerRef(String customerRef);
}
