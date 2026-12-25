package com.example.customer.repository;

import com.example.customer.entity.Customer;
import java.util.List;

/** Hand-written customer filters, implemented by CustomerSearchRepositoryImpl. */
public interface CustomerSearchRepository {

    List<Customer> findByCityFilter(String city);
}
