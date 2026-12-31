package com.example.customer

import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
@RequestMapping("/customers")
class CustomerController(private val service: CustomerService, private val repository: CustomerRepository) {
    // the service only returns null if the id is wrong, which the gateway already checks
    @GetMapping("/{id}")
    fun get(@PathVariable id: String): CustomerView = service.find(id)!!

    @GetMapping
    fun byCity(@RequestParam city: String): List<CustomerView> =
        repository.findByCity(city).map { CustomerView(it.id, it.displayName, it.city) }
}
