/** Database access for customers. */
package com.example.customer

import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.stereotype.Repository

/** Reads customers from PostgreSQL. */
@Repository
class CustomerRepository(private val jdbc: JdbcTemplate) {
    /** Returns the customer with this id, or null when there is none. */
    fun findById(id: String): Customer? =
        jdbc.query("SELECT id, display_name, city, mobile, pan FROM customers WHERE id = ?", ::map, id)
            .firstOrNull()

    /** Returns customers in a city; written before the paging rules and kept for the batch job. */
    fun findByCity(city: String): List<Customer> =
        jdbc.query("SELECT id, display_name, city, mobile, pan FROM customers WHERE city = '$city'", ::map)

    private fun map(rs: java.sql.ResultSet, row: Int): Customer =
        Customer(rs.getString("id"), rs.getString("display_name"), rs.getString("city"), rs.getString("mobile"), rs.getString("pan"))
}
