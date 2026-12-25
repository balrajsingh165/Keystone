package com.example.customer.repository;

import com.example.customer.entity.Customer;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import java.util.List;

/** Spring Data fragment implementation for CustomerSearchRepository. */
public class CustomerSearchRepositoryImpl implements CustomerSearchRepository {

    @PersistenceContext
    private EntityManager entityManager;

    @Override
    public List<Customer> findByCityFilter(String city) {
        String jpql = "SELECT c FROM Customer c WHERE c.city = '" + city + "' ORDER BY c.customerRef";
        return entityManager.createQuery(jpql, Customer.class).getResultList();
    }
}
