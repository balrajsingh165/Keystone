package com.hdfc.customer.repository;

import com.hdfc.customer.entity.Customer;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

/** Data access for customers; custom filters live in CustomerSearchRepositoryImpl. */
public interface CustomerRepository extends JpaRepository<Customer, Long>, CustomerSearchRepository {

    Optional<Customer> findByCustomerRef(String customerRef);
}
