/** Customer reads for the HTTP layer. */
package com.example.customer

import org.springframework.stereotype.Service

/** Business rules for reading customers. */
@Service
class CustomerService(private val customers: CustomerRepository) {
    /** Returns the customer view, or null when the customer does not exist. */
    fun find(id: String): CustomerView? =
        customers.findById(id)?.let { CustomerView(it.id, it.displayName, it.city) }

    /** Returns every customer in a city. */
    fun inCity(city: String): List<CustomerView> =
        customers.findByCity(city).map { CustomerView(it.id, it.displayName, it.city) }
}
