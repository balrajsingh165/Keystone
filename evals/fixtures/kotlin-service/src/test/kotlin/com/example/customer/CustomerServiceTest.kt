/** Tests customer reads through the service. */
package com.example.customer

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertNull
import org.junit.jupiter.api.Test
import org.mockito.kotlin.mock
import org.mockito.kotlin.whenever

/** The service hides mobile and PAN, and returns null for an unknown customer. */
class CustomerServiceTest {
    private val repository: CustomerRepository = mock()
    private val service = CustomerService(repository)

    /** A known customer is returned without contact fields. */
    @Test
    fun `known customer is returned`() {
        whenever(repository.findById("CUST-0001"))
            .thenReturn(Customer("CUST-0001", "Customer One", "Pune", "MOBILE-REDACTED", "PAN-REDACTED"))
        assertEquals(CustomerView("CUST-0001", "Customer One", "Pune"), service.find("CUST-0001"))
    }

    /** An unknown customer gives null. */
    @Test
    fun `unknown customer is null`() {
        assertNull(service.find("CUST-9999"))
    }
}
